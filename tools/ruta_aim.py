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
import subprocess
import sys
import time

from pilot import Pilot, STICK


ZR = 0x200
GUARD = 1 << 43
FIRE = 1 << 42
CAMERA_STICK = 1 << 44
FALLS = ((3636.5, -171.5), (3671.3, -151.4), (3653.0, -199.9), (3687.6, -179.7))
MARKER = b"[botw-coop] ruta sample: "
WEAK_POINT_LIFT = 7.0  # metres au-dessus de la base de RemainsWater_WeakPoint (estimation sur capture, a affiner)
# Ejection de Sidon (relevés ruta9, cinq remontées) : sommet a y ~416, cible 45-52 degres sous l'horizon,
# 60-63 m. Pendant la montée, le pilote vise depuis ce sommet (cible abaissée de la hauteur restante).
APEX_Y = 416.0
BODY_LIFT = 6.4       # m, orbe au-dessus du corps principal « V » (capture ruta10_arc14)
LONG_SHOT = 57.0      # m, fin estimée du vol tendu de la flèche
LONG_SHOT_STEP = 1.5  # m de visée en plus par tir au-delà de LONG_SHOT
ORB_RADIUS = 2.0      # m, rayon apparent de l'orbe pour la tolérance de tir (capture ruta8_arc18)
STICK_FLOOR = 0.22    # sous ce débattement, la caméra ne tourne presque pas (zone morte du jeu)


def fixed(values):
    return tuple(int(value) / 100000 for value in values)


@dataclass(frozen=True)
class Actor:
    kind: str
    key: int
    position: tuple


@dataclass(frozen=True)
class Enemy:
    key: int
    position: tuple
    life: int
    max_life: int


@dataclass(frozen=True)
class Metal:
    key: int
    position: tuple
    name: str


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
    # Mode combat (hors approche de Ruta) : ennemis proches, voir tools/combat_aim.py.
    enemies: tuple = ()
    metals: tuple = ()
    # Derniere sequence d'animation du boss proche (cle, numero, nom), () si inconnue (champ S).
    boss_seq: tuple = ()
    # Horloge en images (champ F) : (image, debut de la sequence du boss, image et montant de la derniere
    # perte de vie du joueur, vie en quarts, image du dernier A de parade chronometree), () si absent.
    frames: tuple = ()
    # Bete du Fleau (champs Q et K) : masque des points faibles allumes (bit n = WeakPointNN, bit 31 = Last),
    # nombre de sequences On/Off vues, et positions {indice: (x, y, z)} en metres (0..16, 17 Last, 18 EyeLid).
    weak_mask: int = -1
    weak_events: int = 0
    weak_points: tuple = ()
    weak_active: frozenset = frozenset()
    weak_calls: int = -1    # appels du jeu a getGanonBeastWeakPointIdxFromBody (-1 : module sans ce compteur)
    weak_last: int = -1     # dernier indice rendu par le jeu
    # Rotation 3x3 des points allumes (lignes de la matrice monde ; colonnes = axes locaux) : ((indice, 9 valeurs), ...).
    weak_rot: tuple = ()
    weak_damage_masks: tuple = ()  # deux masques natifs observes par la routine DamageNN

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
            enemies = []
            metals = []
            boss_seq = ()
            frames = ()
            weak_mask, weak_events, weak_points, weak_active = -1, 0, [], set()
            weak_calls, weak_last = -1, -1
            weak_rot = []
            weak_damage_masks = ()
            for record in fields[24:]:
                if record.startswith(b"Q,"):
                    values = record.split(b",")
                    if len(values) not in (3, 5, 7):
                        return None
                    weak_mask, weak_events = int(values[1], 16), int(values[2])
                    if len(values) >= 5:
                        weak_calls, weak_last = int(values[3]), int(values[4])
                    if len(values) == 7:
                        weak_damage_masks = tuple(int(value, 16) for value in values[5:])
                        if not all(0 <= value <= 0x3ffff or value == 0xffffffff for value in weak_damage_masks):
                            return None
                    continue
                if record.startswith(b"K,") or (weak_mask >= 0 and record.startswith(b"W,")):
                    # Points faibles de la Bete : K, ou W apres un Q (premier module de ganon16, avant le
                    # renommage ; le W de Ruta n'est jamais precede d'un Q).
                    values = record.split(b",")
                    # 6e valeur : bit actif du corps (module apres ganon16) ; 7e a 15e : rotation (apres ganon17)
                    if len(values) not in (5, 6, 15):
                        return None
                    weak_points.append((int(values[1]), tuple(int(v) / 10.0 for v in values[2:5])))
                    if len(values) >= 6 and values[5] == b"1":
                        weak_active.add(int(values[1]))
                    if len(values) == 15:
                        weak_rot.append((int(values[1]), tuple(int(v) / 100.0 for v in values[6:15])))
                    continue
                if record.startswith(b"F,"):
                    frames = tuple(map(int, record.split(b",")[1:]))
                    if len(frames) != 6:
                        return None
                    continue
                if record.startswith(b"S,"):
                    values = record.split(b",")
                    if len(values) != 4:
                        return None
                    boss_seq = (int(values[1], 16), int(values[2]), values[3].decode("ascii"))
                    continue
                if record.startswith(b"E,"):
                    values = record.split(b",")
                    if len(values) != 7:
                        return None
                    enemies.append(Enemy(int(values[1], 16), fixed(values[2:5]), int(values[5]), int(values[6])))
                    continue
                if record.startswith(b"M,"):
                    values = record.split(b",")
                    if len(values) != 6:
                        return None
                    metals.append(Metal(int(values[1], 16), fixed(values[2:5]), values[5].decode("ascii")))
                    continue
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
                # T terminal, G grille, O sphère, D réceptacle. Identifiant de carte, pas une adresse.
                if kind in ("B", "W", "V", "T", "G", "O", "D", "H"):
                    actors.append(Actor(kind, int(key, 16), fixed((x, y, z))))
            fovy, aspect = fixed(fields[10:12])
            return cls(*map(int, fields[:5]), fields[5] == b"1", fixed(fields[6:9]), fovy, aspect, view, tuple(actors), press,
                       cryonis, tuple(enemies), tuple(metals), boss_seq, frames, weak_mask, weak_events,
                       tuple(weak_points), frozenset(weak_active), weak_calls, weak_last, tuple(weak_rot), weak_damage_masks)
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


def shaped(error, gain):
    """Commande de stick proportionnelle, bornée à ±1, relevée au plancher STICK_FLOOR au-delà de 0,5 degré."""
    value = max(-1.0, min(1.0, error * gain))
    if abs(error) > math.radians(0.5) and abs(value) < STICK_FLOOR:
        value = math.copysign(STICK_FLOOR, value)
    return value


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
        self.shots_at = {}
        self.last_ice = None
        self.rearms = 0
        self.failed_rearms = 0
        self.snaps = 0

    def cancel(self):
        if self.drawn:
            # GUARD seul ferait annuler la visee par ZR+B dans le module, et B fait lacher Sidon (essai ruta8) :
            # on relache ZR (une fleche peut partir) plutot que de tomber dans le lac.
            self.pilot.pad(GUARD | FIRE, ms=300)
            self.drawn = False
            self.snapshot("annulation")

    def refine_on_orb(self, steps=10):
        """Affinage visuel avant le tir : la telemetrie donne la base du point faible, l'orbe rose est decale
        (captures ruta8_arc*). Capture GDI de la fenetre, centre de la plus grande tache rose, stick droit
        jusqu'a ~12 px du reticule. Arc toujours tendu (GUARD|ZR). Sans fenetre ou sans tache : rien."""
        pid = getattr(self.pilot, "game_pid", 0)
        if not pid:
            return
        try:
            import ctypes
            import ctypes.wintypes as wt
            from PIL import ImageGrab
            import aim
            from capture_dd import find_main_window
            ctypes.windll.user32.SetProcessDPIAware()
            hwnd = find_main_window(pid)
            rect = wt.RECT()
            ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
        except Exception as exc:  # outil d'essai : l'affinage est facultatif
            self.pilot.log(f"Ruta : affinage visuel indisponible ({exc})")
            return
        w, h = rect.right - rect.left, rect.bottom - rect.top
        top, bottom = int(h * 0.115), int(h * 0.915)
        cx, cy = w / 2.0, (bottom - top) / 2.0
        for step in range(steps):
            img = ImageGrab.grab(bbox=(rect.left, rect.top + top, rect.right, rect.top + bottom), all_screens=True)
            blob = max(aim.blobs(aim.mask_for(img, "pink")), key=lambda b: b[2], default=None)
            if blob is None:
                self.pilot.log("Ruta : affinage visuel, orbe non vu")
                return
            ex, ey = blob[0] - cx, blob[1] - cy
            if abs(ex) < 12 and abs(ey) < 12:
                self.pilot.log(f"Ruta : affinage visuel en {step} pas, écart ({ex:.0f}, {ey:.0f}) px")
                return
            rx = max(-1.0, min(1.0, ex / 180.0))
            ry = max(-1.0, min(1.0, -ey / 180.0))
            self.pilot.pad(GUARD | ZR | CAMERA_STICK, lx=rx * STICK, ly=ry * STICK, ms=200)
            time.sleep(0.2)
            self.pilot.pad(GUARD | ZR, ms=900)
            time.sleep(0.05)
        self.pilot.log(f"Ruta : affinage visuel incomplet, dernier écart ({ex:.0f}, {ey:.0f}) px")

    def snapshot(self, label):
        """Capture d'ecran en arriere-plan (verification a l'image de la visee en l'air)."""
        if getattr(self.pilot, "game_pid", 0):
            self.snaps += 1
            out = self.pilot.log_file.name.rsplit("_route.log", 1)[0] + f"_arc{self.snaps:02d}_{label}.png"
            subprocess.Popen([sys.executable, str(Path(__file__).with_name("capture_dd.py")), str(self.pilot.game_pid), out, "1280"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def load_hits(self, path):
        """Points faibles détruits lors d'une course précédente de la même session : la télémétrie publie encore
        leur acteur (ruta10_arc16 : tirs sur un sceau déjà brisé après redémarrage du pilote)."""
        self.hits_file = path
        try:
            self.hit_targets.update(int(key, 16) for key in json.loads(Path(path).read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass
        if self.hit_targets:
            self.pilot.log("Ruta : points faibles déjà détruits " + ", ".join(f"{k:x}" for k in sorted(self.hit_targets)))

    def save_hits(self):
        path = getattr(self, "hits_file", None)
        if path:
            Path(path).write_text(json.dumps(sorted(f"{k:x}" for k in self.hit_targets)), encoding="utf-8")

    def update(self, sample, now, earlier=None, arrived=None):
        previous, self.previous = self.previous, sample
        changed_visit = previous is not None and previous.visit != sample.visit
        if changed_visit:
            self.last_ice = None
            self.hit_targets.clear()
            self.save_hits()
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
                self.pilot.log(f"Ruta : point faible {self.shot_target:x} détruit")
                self.save_hits()
            self.weak_mask = sample.broken
            self.pilot.log(f"Ruta : points faibles {self.weak_mask:04b}")
        if not sample.view:
            self.cancel()
            self.aligned = 0
            return
        if now < self.wait_until:
            return

        px, py, pz = sample.player
        if 313.5 < py < 315.2 and sample.chance != 1:
            # A la nage (314,6 m) et non sur Sidon (316,2-316,3 m) : « Hold On » des que Sidon est la.
            self.cancel()
            self.pilot.pad(0x1, ms=250)
            self.wait_until = now + 1.2
            if now - getattr(self, "last_hold_log", -99) > 10:
                self.last_hold_log = now
                self.pilot.log("Ruta : à la nage, A pour remonter sur Sidon")
            return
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
        prior = earlier or previous
        rising = prior is not None and prior.visit == sample.visit and py > prior.player[1] + 0.05
        # Pré-visée : pendant la remontée et l'éjection, la caméra suivait la cible au-dessus d'elle (+20 degrés),
        # puis devait descendre de ~65 degrés en l'air à ~18 degrés/s : la fenêtre de ralenti passait (ruta9).
        preaim = arrow and rising and py < APEX_Y - 6.0
        drop = APEX_Y - py if preaim else 0.0
        candidates = []
        for actor in sample.actors:
            if (actor.kind not in ("W", "V") if arrow else actor.kind != "B") or actor.key in self.hit_targets:
                continue
            point = predicted(actor, sample, earlier or previous, lead)
            if actor.kind in ("W", "V"):
                # La position du point faible est la base de l'acteur ; l'orbe lumineux est plus haut (capture
                # ruta8_arc18 : reticule sur la pierre, orbe nettement au-dessus). Le corps principal « V » est lui
                # aussi sur le socle : ruta10_arc14, point V centre, orbe 0,25 ecran plus haut a ~55 m (~6,4 m).
                point = (point[0], point[1] + (WEAK_POINT_LIFT if actor.kind == "W" else BODY_LIFT), point[2])
                # Au-delà du vol tendu (~57 m : Weapon_Bow_014, ArrowFirstSpeed 4,5 -> ArrowStabilitySpeed 3,0), la flèche
                # tombe ; sans modèle sûr des unités, fourchette : +1,5 m par tir déjà manqué sur cette cible (ruta11 :
                # six tirs centrés manqués à 76-79 m).
                if arrow and math.dist(sample.player, actor.position) > LONG_SHOT:
                    point = (point[0], point[1] + LONG_SHOT_STEP * (1 + self.shots_at.get(actor.key, 0)), point[2])
            if drop:
                point = (point[0], point[1] - drop, point[2])
            aim = sample.project(point)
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
            self.pilot.log(f"Ruta : cible {actor.kind} {actor.key:x}, {distance:.1f} m, cap {math.degrees(yaw):+.0f}°")

        if arrow and not self.drawn:
            self.pilot.pad(GUARD | ZR, ms=190)
            self.drawn = True
            self.wait_until = now + 0.18
            self.snapshot("tension")
            return

        if arrow:
            # Tolérance selon le rayon apparent de l'orbe (0,045 fixe auparavant) ; jamais pendant la pré-visée.
            radius = math.atan2(ORB_RADIUS, max(distance, 1.0)) / math.tan(sample.fovy / 2)
            tolerance = max(0.03, min(0.08, 0.55 * radius))
            aligned = (not preaim and screen is not None
                       and abs(screen[0]) * sample.aspect <= tolerance and abs(screen[1]) <= tolerance)
        else:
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
        if (arrow and self.aligned >= 1) or ice_ready:
            if arrow:
                if actor.kind == "W":
                    # Base seule connue : affinage visuel. Corps « V » : tir immediat (fenetre de ralenti, ruta9).
                    self.refine_on_orb()
                self.snapshot("avant_tir")
                self.pilot.pad(GUARD | FIRE, ms=350)
                self.drawn = False
                self.shots += 1
                self.shot_target = actor.key
                self.shots_at[actor.key] = self.shots_at.get(actor.key, 0) + 1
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

        if arrow:
            # Débattement plein en vertical (0,75 limitait la descente à ~18 degrés/s) et plancher hors zone morte.
            rx, ry = shaped(yaw, 2.2), shaped(pitch, 2.2)
        else:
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
    pids = state.get("pids", [])
    pilot = Pilot("127.0.0.1", 47800, str(runs / f"{args.session}_route.log"),
                  pids[args.player - 1] if len(pids) >= args.player else 0)
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    route = RoutePilot(pilot, args.shots)
    route.load_hits(runs / f"{args.session}_ruta_hits.json")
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
