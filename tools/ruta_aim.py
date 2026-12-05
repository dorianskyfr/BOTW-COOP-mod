"""Pilote Vah Ruta à partir de la télémétrie de développement, sans capture d'écran.

Build nécessaire : -DCOOP_REMOTE_PAD -DCOOP_TEST_RUTA. Relais local avec --ruta-telemetry.
Lancer l'approche normalement avec
Cryonis sélectionné, le haut Zora, un arc et des flèches électriques équipés.
Exemple : python tools/ruta_aim.py <essai> 1 --duration 70
"""

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import time

from pilot import Pilot, STICK


ZR = 0x200
GUARD = 1 << 43
FIRE = 1 << 42
CAMERA_STICK = 1 << 44
FALLS = ((3636.5, -171.5), (3671.3, -151.4), (3653.0, -199.9), (3687.6, -179.7))
MARKER = b"[botw-coop] ruta sample: "


def fixed(values):
    return tuple(int(value) / 100000 for value in values)


@dataclass(frozen=True)
class Actor:
    kind: str
    key: int
    position: tuple


@dataclass(frozen=True)
class Sample:
    us: int
    visit: int
    battle: int
    chance: int
    broken: int
    busy: bool
    player: tuple
    fovy: float
    aspect: float
    view: tuple
    actors: tuple
    press: tuple = ()
    # Etat de Cryonis lu dans le jeu : (visee de rune, visee Cryonis, marqueur 0-4, brisable), -1 si inconnu.
    cryonis: tuple = (-1, -1, -1, -1)

    @classmethod
    def parse(cls, line):
        if line.startswith(b"RUTA "):
            wire = line.split(maxsplit=2)
            if len(wire) != 3:
                return None
            payload = wire[2]
        else:
            _, present, payload = line.partition(MARKER)
            if not present:
                return None
        fields = payload.split()
        if len(fields) < 24:
            return None
        try:
            valid_camera = fields[9] == b"1"
            view = fixed(fields[12:24]) if valid_camera else ()
            actors = []
            press = ()
            cryonis = (-1, -1, -1, -1)
            for record in fields[24:]:
                if record.startswith(b"P,"):
                    press = tuple(map(int, record.split(b",")[1:]))
                    if len(press) != 4:
                        return None
                    continue
                if record.startswith(b"C,"):
                    cryonis = tuple(map(int, record.split(b",")[1:]))
                    if len(cryonis) != 4:
                        return None
                    continue
                kind, key, x, y, z = record.decode("ascii").split(",")
                if kind in ("B", "W"):
                    actors.append(Actor(kind, int(key, 16), fixed((x, y, z))))
            fovy, aspect = fixed(fields[10:12])
            return cls(*map(int, fields[:5]), fields[5] == b"1", fixed(fields[6:9]), fovy, aspect, view, tuple(actors), press,
                       cryonis)
        except (ValueError, OverflowError):
            return None

    def project(self, pos):
        if not self.view or not (0.15 < self.fovy < 2.7 and 0.5 < self.aspect < 4):
            return None
        view = self.view
        x, y, z = (sum(view[row + axis] * pos[axis] for axis in range(3)) + view[row + 3]
                   for row in (0, 4, 8))
        if not all(map(math.isfinite, (x, y, z))):
            return None
        depth = -z
        yaw = math.atan2(x, depth)
        pitch = math.atan2(y, math.hypot(x, depth))
        factor = math.tan(self.fovy / 2)
        screen = (x / (depth * factor * self.aspect), y / (depth * factor)) if depth > 0.1 else None
        return yaw, pitch, screen


def predicted(actor, current, previous, lead):
    if previous is None or previous.visit != current.visit:
        return actor.position
    seconds = (current.us - previous.us) / 1e6
    if not 0.0 < seconds <= 0.25:
        return actor.position
    prior = next((p for p in previous.actors if p.key == actor.key and p.kind == actor.kind), None)
    if prior is None:
        return actor.position
    delta = tuple(new - old for new, old in zip(actor.position, prior.position))
    if math.hypot(*delta) > 160 * seconds:
        return actor.position
    return tuple(value + step * lead / seconds for value, step in zip(actor.position, delta))


class RoutePilot:
    def __init__(self, pilot, max_shots):
        self.pilot = pilot
        self.max_shots = max_shots
        self.shots = 0
        self.ice_actions = 0
        self.previous = None
        self.mode = None
        self.drawn = False
        self.target = None
        self.aligned = 0
        self.wait_until = 0.0
        self.climb_at = -10.0
        self.weak_mask = 0
        self.shot_target = None
        self.hit_targets = set()
        self.last_ice = None
        self.rearms = 0
        self.failed_rearms = 0

    def cancel(self):
        if self.drawn:
            self.pilot.pad(GUARD, ms=450)
            self.drawn = False

    def update(self, sample, now, earlier=None, arrived=None):
        previous, self.previous = self.previous, sample
        changed_visit = previous is not None and previous.visit != sample.visit
        if changed_visit:
            self.last_ice = None
            self.hit_targets.clear()
            self.shot_target = None
            self.climb_at = -10.0
            self.wait_until = now
            self.weak_mask = sample.broken
        if self.last_ice and sample.press:
            decision, key, seen = self.last_ice
            sequence, received, down, up = sample.press
            if received >= decision and down >= received:
                if not seen:
                    actor = next((p for p in sample.actors if p.key == key and p.kind == "B"), None)
                    outcome = f"actif à {math.dist(sample.player, actor.position):.2f} m" if actor else "hors relevé"
                    self.pilot.log(f"Ruta : A #{sequence}, du relevé à la réception {(received - decision) / 1000:.1f} ms, "
                                   f"de la réception à la lecture {(down - received) / 1000:.1f} ms, cible {key:x} {outcome}")
                    self.last_ice = (decision, key, sequence)
                    seen = sequence
                if seen == sequence and up >= down:
                    self.pilot.log(f"Ruta : A #{sequence}, durée lue {(up - down) / 1000:.1f} ms")
                    self.last_ice = None
        if sample.battle != 1 or sample.chance not in (0, 1) or sample.busy or changed_visit:
            self.cancel()
            self.mode = self.target = None
            self.aligned = 0
            return
        if sample.broken != self.weak_mask:
            if self.shot_target is not None and sample.broken & ~self.weak_mask:
                self.hit_targets.add(self.shot_target)
            self.weak_mask = sample.broken
            self.pilot.log(f"Ruta : points faibles {self.weak_mask:04b}")
        if not sample.view:
            self.cancel()
            self.aligned = 0
            return
        if now < self.wait_until:
            return

        px, py, pz = sample.player
        if sample.chance == 1 and py < 322.3:
            self.cancel()
            if self.mode != "cascade":
                self.mode = "cascade"
                self.pilot.log("Ruta : ouverture détectée")
            if sample.cryonis[0] == 1:
                # Visee de rune encore ouverte : A y serait pris par Cryonis, pas par « Swim Upward ».
                # L la referme (son etat est lu dans le jeu) ; B ferait lacher Sidon (essai ruta8).
                self.pilot.pad(0x40, ms=200)
                self.wait_until = now + 0.4
                self.pilot.log("Ruta : visée de rune refermée avant la cascade")
                return
            # Les bassins sont au niveau du lac, jusqu'a ~35 m du point haut de leur cascade (essai ruta8 : 31,8 m).
            near = min(math.hypot(px - x, pz - z) for x, z in FALLS)
            if py < 319.3 and near < 40.0:
                self.pilot.pad(0x1, ms=280)
                self.climb_at = now
                self.wait_until = now + 0.65
                self.pilot.log(f"Ruta : A au bassin ({near:.1f} m)")
            return

        arrow = py >= 322.3 and (sample.chance == 1 or now - self.climb_at < 5.0)
        if arrow and self.shots >= self.max_shots:
            self.cancel()
            return
        mode = "arc" if arrow else "cryonis"
        if mode != self.mode:
            self.cancel()
            self.target = None
            self.aligned = 0

        lead = 0.085 if arrow else 0.065
        candidates = []
        for actor in sample.actors:
            if actor.kind != ("W" if arrow else "B") or actor.key in self.hit_targets:
                continue
            aim = sample.project(predicted(actor, sample, earlier or previous, lead))
            distance = math.dist(sample.player, actor.position)
            if aim and (arrow or distance < 95):
                candidates.append((actor, aim, distance))
        if not candidates:
            self.cancel()
            self.aligned = 0
            return
        if arrow:
            # En l'air apres la cascade : le point faible de cette cascade est le plus proche (essai ruta8 : la regle
            # par cap a choisi une cible a 62 m et le tir a manque).
            actor, (yaw, pitch, screen), distance = min(candidates, key=lambda item: item[2])
        else:
            actor, (yaw, pitch, screen), distance = min(
                candidates, key=lambda item: item[2] * 0.01 + abs(item[1][0]) * 0.34 - 0.20 * (item[0].key == self.target))
        cryo_known = sample.cryonis[1] >= 0
        if mode != self.mode:
            self.mode = mode
            if not arrow and not (cryo_known and sample.cryonis[1] == 1):
                self.pilot.pad(0x40, ms=300)
                self.wait_until = now + 0.35
                self.pilot.log("Ruta : activation de Cryonis")
                return
        if not arrow and cryo_known and sample.cryonis[1] == 0:
            # Visee Cryonis refermee (impact, chute...) : L la rouvre, sans risque de la basculer a tort.
            # Trois L sans effet : Link nage a cote de Sidon (rune indisponible) ; A le fait remonter (« Hold On »).
            self.failed_rearms += 1
            if self.failed_rearms > 3:
                self.failed_rearms = 0
                self.pilot.pad(0x1, ms=250)
                self.wait_until = now + 1.2
                self.pilot.log("Ruta : rune indisponible, A pour remonter sur Sidon")
                return
            self.rearms += 1
            self.pilot.pad(0x40, ms=300)
            self.wait_until = now + 0.45
            self.pilot.log(f"Ruta : Cryonis fermé, réarmement n°{self.rearms}")
            return
        if not arrow and cryo_known:
            self.failed_rearms = 0
        if actor.key != self.target:
            self.target = actor.key
            self.aligned = 0
            self.pilot.log(f"Ruta : cible {actor.kind}, {distance:.1f} m, cap {math.degrees(yaw):+.0f}°")

        if arrow and not self.drawn:
            self.pilot.pad(GUARD | ZR, ms=190)
            self.drawn = True
            self.wait_until = now + 0.18
            return

        aligned = screen is not None and max(map(abs, screen)) <= 0.045
        self.aligned = self.aligned + 1 if aligned else 0
        ice_ready = False
        if not arrow and cryo_known:
            # Le jeu dit lui-meme si une cible brisable est sous le reticule (invite « Shatter »).
            ice_ready = sample.cryonis[3] == 1
        elif not arrow and screen is not None and distance <= 32:
            # Un projectile proche couvre davantage de pixels. Le jeu valide
            # le rayon de Cryonis à l'appui sur A.
            vertical = min(0.38, 0.08 + 1.4 / max(distance, 1.0) / math.tan(sample.fovy / 2))
            horizontal = 0.05 + vertical / sample.aspect
            prior = earlier or previous
            ice_ready = (
                abs(screen[0]) <= horizontal and abs(screen[1]) <= vertical
                and prior is not None and prior.visit == sample.visit
                and prior.battle == 1 and prior.chance == 0 and not prior.busy
                and 0 < sample.us - prior.us <= 150000
                and any(p.kind == "B" and p.key == actor.key for p in prior.actors)
            )
        if (arrow and self.aligned >= 2) or ice_ready:
            if arrow:
                self.pilot.pad(GUARD | FIRE, ms=350)
                self.drawn = False
                self.shots += 1
                self.shot_target = actor.key
                self.wait_until = now + max(0.65, min(1.0, distance / 45.0 + 0.15))
            else:
                self.pilot.pad(0x1, ms=240)
                self.ice_actions += 1
                self.last_ice = (sample.us, actor.key, 0)
                if arrived is not None:
                    self.pilot.log(f"Ruta : décision A sur relevé {sample.us}, cible {actor.key:x}, "
                                   f"monotone {now:.6f}, lecture côté pilote {(now - arrived) * 1000:.1f} ms avant")
                # Shatter laisse le réticule ouvert. Un nouvel appui sur L alternerait son état.
                self.wait_until = now + 0.48
            self.aligned = 0
            self.pilot.log(f"Ruta : commande {mode}, à {distance:.1f} m, écran ({screen[0]:+.3f}, {screen[1]:+.3f})")
            return

        rx = max(-1.0, min(1.0, yaw * 1.65))
        ry = max(-0.75, min(0.75, pitch * 1.4))
        buttons = GUARD | ZR if arrow else 0
        self.pilot.pad(buttons | CAMERA_STICK, lx=rx * STICK, ly=ry * STICK, ms=100)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("session")
    cli.add_argument("player", type=int, choices=(1, 2))
    cli.add_argument("--duration", type=float, default=65.0)
    cli.add_argument("--shots", type=int, default=5)
    cli.add_argument("--journal", action="store_true", help="lire l’ancien flux dans le journal d’Eden")
    args = cli.parse_args()
    if args.duration <= 0 or args.shots < 0:
        cli.error("durée positive et nombre maximal de tirs positif ou nul requis")
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    suffix = "" if args.player == 1 else str(args.player)
    game_log = runs / f"{args.session}_game{suffix}.txt"
    pilot = Pilot("127.0.0.1", 47800, str(runs / f"{args.session}_route.log"))
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    route = RoutePilot(pilot, args.shots)
    count = 0
    last_sample_at = time.monotonic()
    try:
        if not args.journal:
            pilot.subscribe_ruta()
        with game_log.open("rb") if args.journal else (runs / f"{args.session}_ruta{suffix}.txt").open("wb") as stream:
            if args.journal:
                stream.seek(0, 2)
            remainder = b""
            end = time.monotonic() + args.duration
            while time.monotonic() < end and pilot.alive and route.weak_mask != 0b1111:
                if args.journal:
                    batch = remainder + stream.read(65536)
                    lines = batch.split(b"\n")
                    remainder = lines.pop()
                    records = [(time.monotonic(), line) for line in lines]
                else:
                    records = pilot.read_ruta(0.10)
                    for _, line in records:
                        stream.write(line + b"\n")
                earlier = latest = None
                arrived = None
                for at, line in records:
                    sample = Sample.parse(line)
                    if sample and (latest is None or sample.us > latest.us):
                        earlier = latest
                        latest = sample
                        arrived = at
                        count += 1
                now = time.monotonic()
                if latest and (route.previous is None or latest.us > route.previous.us):
                    last_sample_at = now
                    route.update(latest, now, earlier, arrived)
                elif now - last_sample_at > 0.25:
                    route.cancel()
                if args.journal:
                    time.sleep(0.022)
    finally:
        route.cancel()
        pilot.log(f"Ruta : {count} relevés, {route.ice_actions} Cryonis, {route.rearms} réarmements, {route.shots} tirs, points faibles {route.weak_mask:04b}")
        pilot.sock.close()


if __name__ == "__main__":
    main()
