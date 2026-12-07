"""Pilote de combat a l'arc generique, a partir de la telemetrie de developpement (outil de dev, jamais distribue).

Build necessaire : -DCOOP_REMOTE_PAD -DCOOP_TEST_RUTA (flux « RUTA » du module, mode combat hors de Ruta :
camera, joueur et ennemis proches « E,cle,x,y,z,vie,viemax »). Le relais doit tourner en local avec
--ruta-telemetry (tools/run-live.ps1 -RelayArgs '--ruta-telemetry').

  python tools/combat_aim.py <essai> <joueur 1|2> --target d6e23967 [--duration 120] [--shots 20]
         [--arena CX CZ R] [--keep 18 34]

Principe (repris de tools/ruta_aim.py) :
- la matrice de vue donne les axes de la camera : deplacement au stick gauche sans calibration ;
- la cible est projetee a l'ecran ; le stick droit (CAMERA_STICK) ramene la projection au reticule ;
- la position est anticipee d'apres les deux derniers releves, sauf saut (teleportation) ;
- la chute de la fleche est compensee en relevant le point vise (--drop, m par m^2 de distance) ;
- on ne tire qu'apres deux releves alignes ; un tir est « touche » si la vie lue de la cible baisse.
Seules des commandes de manette sont envoyees ; aucune vie n'est ecrite.
"""

import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import zlib

from pilot import Pilot, STICK
from ruta_aim import CAMERA_STICK, FIRE, GUARD, ZR, Sample, shaped

WARP_JUMP = 6.0  # m entre deux releves (<0,2 s) : teleportation, l'anticipation repart de zero


# Vitesse de la camera arc bande (tools/camera_rate.py, essai aim2, Eden) : ~0,48 x s^2 rad/s pour un
# debattement s du stick droit (0,22 -> 0,02 rad/s ; 1,0 -> 0,48 rad/s).
CAMERA_RATE = 0.48


# Arcs reconnus dans les messages WPN (CRC32 du nom d'acteur) : Weapon_Bow_001 a 099, plus les arcs nommes.
BOW_CRCS = {format(zlib.crc32(name.encode()) & 0xFFFFFFFF, "08x")
            for name in [f"Weapon_Bow_{n:03d}" for n in range(1, 100)] + ["Weapon_Bow_071", "Weapon_Bow_072"]}


def carries_bow(carried, now, fresh=2.0):
    """(flux WPN recent, arc porte) d'apres {emplacement: (crc, instant)}."""
    recent = [crc for crc, at in carried.values() if now - at <= fresh]
    return bool(recent), any(crc in BOW_CRCS for crc in recent)


def rate_stick(error, gain):
    """Debattement pour tourner a gain x erreur rad/s, en inversant la courbe quadratique du jeu."""
    wanted = min(abs(error) * gain, CAMERA_RATE)
    return math.copysign(math.sqrt(wanted / CAMERA_RATE), error) if error else 0.0


def camera_axes(sample):
    """Avant et droite horizontaux de la camera, dans le monde (lignes 2 et 0 de la matrice de vue)."""
    v = sample.view
    fx, fz = -v[8], -v[10]
    rx, rz = v[0], v[2]
    nf, nr = math.hypot(fx, fz) or 1.0, math.hypot(rx, rz) or 1.0
    return (fx / nf, fz / nf), (rx / nr, rz / nr)


def move_stick(sample, wx, wz):
    """Stick gauche (lx, ly) pour aller dans la direction monde (wx, wz)."""
    norm = math.hypot(wx, wz)
    if norm < 1e-6:
        return 0.0, 0.0
    wx, wz = wx / norm, wz / norm
    (fx, fz), (rx, rz) = camera_axes(sample)
    ly, lx = wx * fx + wz * fz, wx * rx + wz * rz
    scale = max(abs(lx), abs(ly), 1e-6)
    return lx / scale, ly / scale


class BowFighter:
    def __init__(self, pilot, args):
        self.pilot = pilot
        self.args = args
        self.target = int(args.target, 16) if args.target else None
        self.previous = None
        self.track = None          # (us, position) du dernier releve de la cible
        self.velocity = (0.0, 0.0, 0.0)
        self.drawn = False
        self.aligned = 0
        self.wait_until = 0.0
        self.shots = 0
        self.hits = 0
        self.pending = None        # (instant du tir, vie avant le tir, distance, ecart ecran)
        self.last_life = None
        self.misses_in_row = 0
        self.lift_bonus = 0.0
        self.last_log = 0.0
        self.last_status = 0.0
        self.snaps = 0
        self.heals = 0
        self.healed_at = -1e9
        self.bow_changes = 0
        self.bow_lost_at = None
        self.material_column = getattr(args, "heal_column", 1)

    def hold_and_capture(self, label):
        """Capture de la fenetre arc bande (verification a l'image du reticule et de la cible)."""
        pid = getattr(self.pilot, "game_pid", 0)
        if not pid:
            return
        self.snaps += 1
        out = self.pilot.log_file.name.rsplit(".log", 1)[0] + f"_{label}.png"
        proc = subprocess.Popen([sys.executable, str(Path(__file__).with_name("capture_dd.py")), str(pid), out, "1280"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.monotonic() + 6
        while proc.poll() is None and time.monotonic() < end:
            self.pilot.pad(GUARD | ZR, ms=500)   # arc garde tendu pendant la capture
            time.sleep(0.35)
        self.log(f"capture {out}")

    def press(self, button, count=1, gap=0.4):
        for _ in range(count):
            self.pilot.pad(button, ms=150)
            time.sleep(gap)

    def open_inventory(self):
        """Arc relache, menu ouvert sur l'ecran Inventaire (dernier onglet et curseur gardes par le jeu)."""
        self.cancel()
        self.aligned = 0
        # Arc tendu : le module annule d'abord la visee (ZR+B, 350 ms, remote_pad_aim.hpp) et avale toute
        # autre commande pendant ce temps ; sans attente, le + etait perdu et le dernier + ouvrait le menu.
        self.pilot.pad(0, ms=100)
        time.sleep(0.8)
        self.press(0x400, gap=1.6)               # +
        # Le menu rouvre le dernier ecran (essai aim2 : « Systeme ») : L, L (Journal), R (Inventaire).
        for button in (0x40, 0x40, 0x80):
            self.press(button, gap=0.9)

    def change_bow(self):
        """Equipe le premier arc restant apres la casse de l'arc equipe (essai aim2 : 20 tirs par Weapon_Bow_033).

        Depuis l'onglet Materiaux (colonne --heal-column), GAUCHE en colonne 1 passe a l'onglet precedent,
        en colonne 5 : Armures, Boucliers puis Arcs. A, A (« Equiper ») sur la colonne 1, puis retour a la
        colonne 1 des Materiaux par DROITE (15 appuis) et fermeture par B."""
        self.bow_changes += 1
        self.open_inventory()
        self.press(0x1000, self.material_column + 10 + 4)   # GAUCHE : Arcs, colonne 1
        self.press(0x1, gap=0.8)
        self.press(0x1, gap=1.0)                             # « Equiper »
        self.press(0x4000, 15)                               # DROITE : Materiaux, colonne 1
        self.material_column = 1
        self.press(0x2, 2, gap=0.9)
        self.bow_lost_at = None
        self.wait_until = time.monotonic() + 1.0
        self.log(f"arc casse : changement d'arc n.{self.bow_changes} par le menu")

    def heal(self, hp):
        """Mange --eat fois l'objet sous le curseur du menu (+, A « Manger », A...), puis ferme.

        Le menu garde son onglet et son curseur : il faut l'avoir laisse une fois sur un fruit
        (essai aim2 : Materiaux, Durian royal, 3 coeurs). La vie est relue apres coup (message HP)."""
        self.heals += 1
        self.open_inventory()
        for _ in range(self.args.eat):
            self.pilot.pad(0x1, ms=150)          # A : menu de l'objet
            time.sleep(0.8)
            self.pilot.pad(0x1, ms=150)          # A : « Manger »
            time.sleep(3.2)
        # Fermeture par B, B et non + : si un « Manger » a ete perdu (animation plus longue, objet epuise),
        # B ferme la fenetre de l'objet puis le menu ; + laissait le menu ouvert (essai aim2).
        for _ in range(2):
            self.pilot.pad(0x2, ms=150)
            time.sleep(0.9)
        self.healed_at = time.monotonic()
        self.wait_until = self.healed_at + 0.3
        self.log(f"soin n.{self.heals} : vie {hp}/{self.hp_max} -> {self.pilot.hp.get(self.pilot.target, ('?',))[0]} "
                 "(message HP envoye une fois par seconde)")

    def log(self, text):
        self.pilot.log(f"combat : {text}")

    def cancel(self):
        if self.drawn:
            self.pilot.pad(GUARD | FIRE, ms=250)   # relache la fleche (annuler par B ferait rouler/lacher)
            self.drawn = False

    def pick(self, sample):
        alive = [e for e in sample.enemies if e.life != 0]
        if self.target is not None:
            return next((e for e in alive if e.key == self.target), None)
        if not alive:
            return None
        return min(alive, key=lambda e: math.dist(sample.player, e.position))

    def update(self, sample, now):
        previous, self.previous = self.previous, sample
        if sample.busy or not sample.view:
            self.cancel()
            self.aligned = 0
            return
        enemy = self.pick(sample)
        if enemy is None:
            self.cancel()
            self.track = None
            if now - self.last_log > 3:
                self.last_log = now
                self.log("cible absente du releve")
            return

        # Vie et resultat du dernier tir.
        if self.last_life is not None and 0 <= enemy.life < self.last_life:
            if self.pending is None:
                # Baisse sans tir en vol : coup du partenaire (ou autre source), pas compte ici.
                self.log(f"vie {self.last_life} -> {enemy.life}/{enemy.max_life} sans tir en vol (partenaire ?)")
            else:
                self.hits += 1
                self.misses_in_row = 0
                self.log(f"TOUCHE n.{self.hits} : vie {self.last_life} -> {enemy.life}/{enemy.max_life} "
                         f"(tir n.{self.shots}, {self.pending[2]:.1f} m)")
                self.pending = None
        self.last_life = enemy.life
        if self.pending and now - self.pending[0] > 1.6:
            # Pas de correction automatique : un manque peut venir d'un drone ou d'un bouclier de vent,
            # pas seulement de la visee (essai aim1 : touches et manques a ecarts egaux).
            self.misses_in_row += 1
            self.log(f"manque (tir n.{self.shots}, {self.pending[2]:.1f} m, ecart {self.pending[3]})")
            self.pending = None

        # Suivi : vitesse et teleportation.
        warped = False
        if self.track is not None:
            dt = (sample.us - self.track[0]) / 1e6
            if 0 < dt <= 0.25:
                step = [a - b for a, b in zip(enemy.position, self.track[1])]
                if math.hypot(*step) > WARP_JUMP:
                    warped = True
                    self.velocity = (0.0, 0.0, 0.0)
                else:
                    self.velocity = tuple(0.6 * s / dt + 0.4 * v for s, v in zip(step, self.velocity))
        self.track = (sample.us, enemy.position)
        if warped:
            self.log(f"teleportation de {enemy.key:x} vers ({enemy.position[0]:.1f}, {enemy.position[1]:.1f}, {enemy.position[2]:.1f})")
            self.aligned = 0
            self.wait_until = max(self.wait_until, now + 0.25)
        if now < self.wait_until:
            return

        px, py, pz = sample.player
        distance = math.dist(sample.player, enemy.position)
        flat = math.hypot(enemy.position[0] - px, enemy.position[2] - pz)
        anim, anim_at = self.pilot.enemy_anims.get(f"{enemy.key:08x}", ("?", 0.0))

        # Survie : vie du joueur (messages HP du relais). Sous le seuil, pendant une attaque de la cible,
        # l'arc est relache et Link court de cote (perpendiculairement a la cible) pendant ~1 s.
        hp, self.hp_max = self.pilot.hp.get(self.pilot.target, (None, 0))
        if hp is not None and self.hp_max > 0:
            if (hp <= self.args.heal_below * self.hp_max and self.heals < self.args.heals
                    and now - self.healed_at > 8):
                self.heal(hp)
                return
            low = hp <= self.args.dodge_below * self.hp_max
            if low and anim.startswith("Attack") and now - anim_at < 2.0 and now - getattr(self, "dodged_at", 0) > 2.5:
                self.cancel()
                self.aligned = 0
                time.sleep(0.4)   # fin de l'annulation de visee du module (350 ms)
                side = 1 if int(now) % 2 else -1
                wx, wz = enemy.position[0] - px, enemy.position[2] - pz
                lx, ly = move_stick(sample, -wz * side, wx * side)
                self.pilot.pad(0x2, lx=lx * STICK, ly=ly * STICK, ms=1000)   # B : course
                self.dodged_at = now
                self.wait_until = now + 1.0
                self.log(f"esquive pendant {anim} (vie {hp}/{self.hp_max})")
                return

        # Arc casse : plus aucun arc dans les objets portes (WPN) depuis 3 s alors que le flux est vivant.
        alive, bow = carries_bow(getattr(self.pilot, "carried", {}).get(self.pilot.target, {}), now)
        if alive and not bow:
            if self.bow_lost_at is None:
                self.bow_lost_at = now
            elif now - self.bow_lost_at > 3.0 and self.bow_changes < self.args.bow_changes:
                self.change_bow()
                return
        else:
            self.bow_lost_at = None

        # Position : rester entre keep[0] et keep[1] m, dans l'arene si elle est donnee.
        near, far = self.args.keep
        move = None
        if self.args.arena:
            cx, cz, radius = self.args.arena
            off = math.hypot(px - cx, pz - cz)
            if off > radius:
                move = (cx - px, cz - pz)
        if move is None and flat > far:
            move = (enemy.position[0] - px, enemy.position[2] - pz)
        elif move is None and flat < near:
            move = (px - enemy.position[0], pz - enemy.position[2])
        if move is not None:
            self.cancel()
            self.aligned = 0
            lx, ly = move_stick(sample, *move)
            self.pilot.pad(0, lx=lx * STICK, ly=ly * STICK, ms=250)
            if now - self.last_log > 2:
                self.last_log = now
                self.log(f"placement : {flat:.1f} m de la cible, joueur ({px:.1f}, {pz:.1f})")
            return

        if self.shots >= self.args.shots:
            self.cancel()
            return
        if not self.drawn:
            self.pilot.pad(GUARD | ZR, ms=190)
            self.drawn = True
            self.aligned = 0
            self.wait_until = now + 0.35
            return

        # Point vise : anticipation (temps de vol ~ distance / vitesse de fleche) et chute.
        flight = distance / self.args.arrow_speed + self.args.lead
        point = [p + v * flight for p, v in zip(enemy.position, self.velocity)]
        point[1] += self.args.drop * distance * distance + self.lift_bonus + self.args.lift
        aim = sample.project(point)
        if aim is None or aim[2] is None:
            # Cible derriere la camera : demi-tour au stick droit.
            self.pilot.pad(GUARD | ZR | CAMERA_STICK, lx=STICK, ly=0, ms=120)
            self.aligned = 0
            return
        yaw, pitch, screen = aim
        radius = math.atan2(self.args.radius, max(distance, 1.0)) / math.tan(sample.fovy / 2)
        tolerance = max(0.01, min(self.args.tolerance, 0.5 * radius))
        aligned = abs(screen[0]) * sample.aspect <= tolerance and abs(screen[1]) <= tolerance
        self.aligned = self.aligned + 1 if aligned else 0
        if anim.startswith("Warp") and now - anim_at < 3.0:
            # Teleportation en cours : la cible disparait ou n'est pas encore touchable. Limite a 3 s :
            # l'annonce EAS suivante peut manquer (essai aim2 : « Warp_Disappear » garde 30 s, cible visible).
            self.aligned = 0
        if self.aligned >= self.args.steady and (self.pending is None or now - self.pending[0] > 1.6):
            if self.snaps < self.args.snap:
                self.hold_and_capture(f"tir{self.shots + 1:02d}_ecran{screen[0]:+.3f}_{screen[1]:+.3f}")
            self.pilot.pad(GUARD | FIRE, ms=300)
            self.drawn = False
            self.shots += 1
            fired = time.monotonic()   # apres une eventuelle capture
            self.pending = (fired, enemy.life, distance, f"({screen[0]:+.3f}, {screen[1]:+.3f})")
            self.aligned = 0
            self.wait_until = fired + 0.5
            self.log(f"tir n.{self.shots} sur {enemy.key:x} ({anim}) a {distance:.1f} m, vie {enemy.life}, "
                     f"ecran ({screen[0]:+.3f}, {screen[1]:+.3f}), vitesse ({self.velocity[0]:+.1f}, {self.velocity[2]:+.1f})")
            return
        rx, ry = rate_stick(yaw, self.args.rate_gain), rate_stick(pitch, self.args.rate_gain)
        self.pilot.pad(GUARD | ZR | CAMERA_STICK, lx=rx * STICK, ly=ry * STICK, ms=100)
        if now - self.last_status > 1.0:
            # Etat de visee (essai aim2 : ecart vertical de -0,1 garde 20 s sans tir).
            self.last_status = now
            self.log(f"visee {anim} {distance:.1f} m : ecran ({screen[0]:+.3f}, {screen[1]:+.3f}) "
                     f"angles ({yaw:+.3f}, {pitch:+.3f}) stick ({rx:+.2f}, {ry:+.2f}) tolerance {tolerance:.3f}")


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("session")
    cli.add_argument("player", type=int, choices=(1, 2))
    cli.add_argument("--target", help="cle hexadecimale de l'ennemi (defaut : le plus proche)")
    cli.add_argument("--duration", type=float, default=90.0)
    cli.add_argument("--shots", type=int, default=20)
    cli.add_argument("--arena", type=float, nargs=3, metavar=("CX", "CZ", "R"))
    cli.add_argument("--keep", type=float, nargs=2, default=(14.0, 36.0), metavar=("MIN", "MAX"))
    cli.add_argument("--arrow-speed", type=float, default=60.0, help="m/s, pour l'anticipation")
    cli.add_argument("--lead", type=float, default=0.05, help="s ajoutees au temps de vol (latence)")
    cli.add_argument("--drop", type=float, default=0.0008, help="releve du point vise, m par m^2 de distance")
    cli.add_argument("--lift", type=float, default=0.0, help="releve fixe du point vise (m)")
    cli.add_argument("--radius", type=float, default=1.5, help="rayon apparent de la zone a toucher (m)")
    cli.add_argument("--gain", type=float, default=2.2, help="(ancien gain lineaire, inutilise)")
    cli.add_argument("--rate-gain", type=float, default=3.0, help="vitesse de camera visee = gain x erreur (1/s)")
    cli.add_argument("--snap", type=int, default=0, help="captures arc tendu avant les N premiers tirs")
    cli.add_argument("--tolerance", type=float, default=0.025, help="ecart ecran maximal pour tirer")
    cli.add_argument("--steady", type=int, default=3, help="releves alignes consecutifs avant le tir")
    cli.add_argument("--dodge-below", type=float, default=0.5, help="part de la vie sous laquelle esquiver")
    cli.add_argument("--heal-below", type=float, default=0.0,
                     help="part de la vie sous laquelle manger (0 : jamais ; menu laisse sur un fruit)")
    cli.add_argument("--heals", type=int, default=6, help="nombre maximal de soins")
    cli.add_argument("--eat", type=int, default=3, help="objets manges par soin")
    cli.add_argument("--heal-column", type=int, default=1, help="colonne du fruit dans l'onglet Materiaux (1 a 5)")
    cli.add_argument("--bow-changes", type=int, default=3, help="changements d'arc maximum (arc casse)")
    args = cli.parse_args()
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    pids = state.get("pids", [])
    pilot = Pilot("127.0.0.1", 47800, str(runs / f"{args.session}_combat{args.player}.log"),
                  pids[args.player - 1] if len(pids) >= args.player else 0)
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    fighter = BowFighter(pilot, args)
    count = 0
    last_sample_at = time.monotonic()
    try:
        pilot.subscribe_ruta()
        with (runs / f"{args.session}_combat{args.player}.txt").open("wb") as stream:
            end = time.monotonic() + args.duration
            while time.monotonic() < end and pilot.alive:
                latest = None
                for _, line in pilot.read_ruta(0.10):
                    stream.write(line + b"\n")
                    sample = Sample.parse(line)
                    if sample and (latest is None or sample.us > latest.us):
                        latest = sample
                        count += 1
                now = time.monotonic()
                if latest and (fighter.previous is None or latest.us > fighter.previous.us):
                    last_sample_at = now
                    fighter.update(latest, now)
                elif now - last_sample_at > 0.3:
                    fighter.cancel()
                if fighter.last_life == 0:
                    fighter.log("vie de la cible a 0")
                    break
    finally:
        fighter.cancel()
        fighter.log(f"{count} releves, {fighter.shots} tirs, {fighter.hits} touches")
        pilot.sock.close()


if __name__ == "__main__":
    main()
