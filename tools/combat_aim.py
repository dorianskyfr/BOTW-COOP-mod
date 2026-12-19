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
from dataclasses import replace
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import zlib

from beast_aim import plan_flank, preferred_turn
from pilot import Pilot, STICK
from ruta_aim import CAMERA_STICK, FIRE, GUARD, ZR, Enemy, Sample, shaped

# Bete du Fleau : cle synthetique d'un point faible (base + indice du corps) et absence volontaire de cible.
BEAST_KEY = 0x9B3E2EFF
WEAK_KEY_BASE = 0x7EA00000
WEAK_KEYS = range(WEAK_KEY_BASE, WEAK_KEY_BASE + 18)
NO_SHOT = object()

SPUR_DISTANCE = 100.0  # m : au-dela, eperon (A) pendant l'approche de la Bete
WARP_JUMP = 6.0  # m entre deux releves (<0,2 s) : teleportation, l'anticipation repart de zero
MELEE_WINDOW = 4.0  # s pendant lesquelles relever les variations de vie apres une ouverture
MELEE_REACH = 3.5
MELEE_PRESS = 0.18
MELEE_RELEASE = 0.20
ZL, X_BUTTON, Y_BUTTON, A_BUTTON = 0x100, 0x4, 0x8, 0x1
PARRY_FRAME = 1 << 40   # module : A a l'image X apres le debut de la sequence surveillee (input_inject.cpp)


def laser_impact_frame(distance):
    """Image d'Attack_Eye_End ou la vie du joueur baisse sous le laser de Ganon (ajustement de ganon13)."""
    return round(0.2156 * distance - 0.126)


# Vitesse de la camera arc bande (tools/camera_rate.py, essai aim2, Eden) : ~0,48 x s^2 rad/s pour un
# debattement s du stick droit (0,22 -> 0,02 rad/s ; 1,0 -> 0,48 rad/s).
CAMERA_RATE = 0.48


# Arcs reconnus dans les messages WPN (CRC32 du nom d'acteur) : Weapon_Bow_001 a 099, plus les arcs nommes.
LIGHT_BOW_CRC = "e2275888"  # Weapon_Bow_071
BOW_CRCS = {format(zlib.crc32(name.encode()) & 0xFFFFFFFF, "08x")
            for name in [f"Weapon_Bow_{n:03d}" for n in range(1, 100)] + ["Weapon_Bow_071", "Weapon_Bow_072"]}


def carries_bow(carried, now, fresh=2.0):
    """(flux WPN recent, arc porte) d'apres {emplacement: (crc, instant)}."""
    recent = [crc for crc, at in carried.values() if now - at <= fresh]
    return bool(recent), any(crc in BOW_CRCS for crc in recent)


def eye_normal(rot, point, center):
    """Face d'un point faible : axe local (colonne de la rotation, lignes monde en 9 valeurs) le plus aligne avec
    centre -> point, oriente vers l'exterieur. Rend (normale, indice d'axe, alignements) ou None."""
    out = [p - c for p, c in zip(point, center)]
    norm = math.hypot(*out)
    if norm < 1e-3:
        return None
    out = [v / norm for v in out]
    axes = [(rot[j], rot[3 + j], rot[6 + j]) for j in range(3)]
    dots = [sum(a * o for a, o in zip(axis, out)) for axis in axes]
    best = max(range(3), key=lambda j: abs(dots[j]))
    sign = 1.0 if dots[best] >= 0 else -1.0
    normal = tuple(sign * v for v in axes[best])
    if math.hypot(normal[0], normal[2]) < 0.3:
        return None   # oeil tourne vers le haut ou le bas : pas de direction au sol
    return normal, best, dots


def orbit_offset(step, alternate):
    """Decalage d'orbite en pas : 0, 1, 2... ou, depuis la face, 0, +1, -1, +2, -2..."""
    if not alternate:
        return step
    return (step + 1) // 2 * (1 if step % 2 else -1)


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
        eye = getattr(args, "weak_index", None)
        self.weak_choices = (eye,) if eye is not None else tuple(getattr(args, "weak_candidates", None) or ())
        self.weak_near = getattr(args, "weak_near", 0.0) or 0.0
        self.weak_unlit = bool(getattr(args, "weak_unlit", False))
        self.last_damage_masks = ()
        self.flank_key = None
        self.flank_ready = False
        self.flank_sector = 0
        self.flank_turns = ()
        self.flank_progress = (0.0, math.inf)
        self.weak_key = None
        self.previous = None
        self.track = None          # (us, position) du dernier releve de la cible
        self.velocity = (0.0, 0.0, 0.0)
        self.drawn = False
        self.aligned = 0
        self.wait_until = 0.0
        self.shots = 0
        self.hits = 0
        self.pending = None        # (instant du tir, vie avant le tir, distance, ecart ecran)
        self.pending_eye = None    # (indice et compteur natif au depart du tir)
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
        self.swaps = 0
        self.arrow_index = 0       # 0 : NormalArrow, 1 : BombArrow (roue des fleches)
        self.bombs = 0
        self.bomb_cycle = None     # instant de l'animation pendant laquelle la derniere bombe a ete lancee
        self.bow_shots = 0         # tirs depuis le dernier changement d'arc (Weapon_Bow_033 : 20 tirs)
        # Corps a corps (--melee) : esquive ou parade pendant une attaque, puis Y (deluge si l'esquive est parfaite).
        self.melee_cycle = None    # instant de l'animation d'attaque deja traitee
        self.melee_tries = 0
        self.melee_try = None      # (instant, type, delai, vie de la cible avant, vie du joueur avant)
        self.melee_plan = None     # (instant d'execution, type, delai)
        self.flurry_from = self.flurry_until = 0.0
        self.swing_at = 0.0
        self.swing_pressed = False
        self.melee_stats = {}      # (type, delai) -> [essais, baisse de vie du boss, coups recus]
        self.melee_hits = 0
        self.melee_snap_at = None
        self.seen_anim = None      # derniere animation journalisee (corps a corps : chronologie complete)
        # Parade (--parry-anims) : laser de Ganon (Attack_Eye_*), ZL tenu et A repete jusqu'a la fin du rayon.
        self.boss_seq_count = None  # numero de la derniere sequence du boss lue (champ S de la telemetrie)
        self.parry_cycle = None
        self.parries = 0
        self.parry_press = False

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

    def capture_async(self, label):
        """Capture sans attente (corps a corps : les appuis continuent pendant la copie d'ecran)."""
        pid = getattr(self.pilot, "game_pid", 0)
        if not pid:
            return
        self.snaps += 1
        out = self.pilot.log_file.name.rsplit(".log", 1)[0] + f"_{label}.png"
        subprocess.Popen([sys.executable, str(Path(__file__).with_name("capture_dd.py")), str(pid), out, "1280"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
        """Equipe un autre arc quand plus aucun arc n'est porte (arc casse, ou lache sous une decharge).

        Roue des arcs : ZR + DROITE maintenus, stick droit a droite, DROITE relachee. L'ancien passage
        par le menu comptait les onglets ; il tombait sur le mauvais quand un onglet etait vide ou que le
        curseur n'etait pas prepare (essais aim5, aim8 : « Equiper » sur une armure)."""
        self.bow_changes += 1
        self.cancel()
        self.aligned = 0
        self.pilot.pad(0, ms=100)
        time.sleep(0.5)
        held = GUARD | ZR | 0x4000
        end = time.monotonic() + 1.0
        while time.monotonic() < end:
            self.pilot.pad(held, ms=400)
            time.sleep(0.2)
        self.pilot.pad(held | CAMERA_STICK, lx=STICK, ly=0, ms=250)
        time.sleep(0.3)
        self.pilot.pad(held, ms=400)
        time.sleep(0.3)
        self.pilot.pad(GUARD, ms=200)
        self.bow_shots = 0
        self.bow_lost_at = None
        self.wait_until = time.monotonic() + 1.0
        self.log(f"plus d'arc porte : changement d'arc n.{self.bow_changes} a la roue (DROITE + stick)")

    def quick_swap(self):
        """Change d'arc avant la casse, sans menu : arc tendu, DROITE maintenue (roue des arcs), stick droit
        a droite (arc suivant), DROITE relachee (equipe). Commande montree par le jeu au debut du combat du
        Fleau du Feu (essai aim6) ; le menu (change_bow) tombait sur le mauvais onglet (essai aim5)."""
        self.swaps += 1
        held = GUARD | ZR | 0x4000
        end = time.monotonic() + 1.0
        while time.monotonic() < end:
            self.pilot.pad(held, ms=400)
            time.sleep(0.2)
        self.pilot.pad(held | CAMERA_STICK, lx=STICK, ly=0, ms=250)
        time.sleep(0.3)
        self.pilot.pad(held, ms=400)
        time.sleep(0.3)
        if self.swaps == 1 and getattr(self.pilot, "game_pid", 0):
            self.hold_and_capture("roue_des_arcs")
        self.pilot.pad(GUARD | ZR, ms=400)
        time.sleep(0.5)
        self.bow_shots = 0
        self.aligned = 0
        self.log(f"changement d'arc n.{self.swaps} a la roue (DROITE + stick), avant la casse")

    def switch_arrows(self, step):
        """Fleches suivantes (step=+1) ou precedentes (-1) a la roue : arc tendu, GAUCHE maintenue, stick droit.
        Ordre de l'inventaire du point d'essai : NormalArrow puis BombArrow."""
        held = GUARD | ZR | 0x1000
        end = time.monotonic() + 1.0
        while time.monotonic() < end:
            self.pilot.pad(held, ms=400)
            time.sleep(0.2)
        self.pilot.pad(held | CAMERA_STICK, lx=STICK * step, ly=0, ms=250)
        time.sleep(0.3)
        self.pilot.pad(held, ms=400)
        time.sleep(0.3)
        self.pilot.pad(GUARD | ZR, ms=400)
        time.sleep(0.4)
        self.arrow_index += step
        self.aligned = 0
        self.log(f"fleches : roue {'+' if step > 0 else '-'}1 -> {'BombArrow' if self.arrow_index else 'NormalArrow'}")

    def throw_bomb(self, cycle, distance):
        """Arc relache (Link reste face a la camera), L : bombe sortie, R : lancer, L apres le delai : explosion."""
        self.bomb_cycle = cycle
        delays = getattr(self.args, "bomb_detonate", [1.5])
        delay = delays[self.bombs % len(delays)]
        self.bombs += 1
        self.pilot.pad(GUARD | FIRE, ms=250)
        self.drawn = False
        time.sleep(0.8)                      # fin de l'annulation de visee du module
        self.press(0x40, gap=0.8)            # L : bombe sortie
        self.press(0x80, gap=delay)          # R : lancer
        self.press(0x40, gap=0.3)            # L : explosion
        self.aligned = 0
        self.wait_until = time.monotonic() + 0.8
        self.log(f"bombe n.{self.bombs} lancee a {distance:.1f} m pendant {self.pilot.enemy_anims.get(f'{self.target:08x}', ('?',))[0]}, "
                 f"explosion apres {delay:.1f} s")

    def heal(self, hp):
        """Mange --eat fois l'objet sous le curseur du menu (+, A « Manger », A...), puis ferme.

        Le menu garde son onglet et son curseur : il faut l'avoir laisse une fois sur un fruit
        (essai aim2 : Materiaux, Durian royal, 3 coeurs). La vie est relue apres coup (message HP)."""
        self.heals += 1
        self.open_inventory()
        # Fin du changement de page (R vers l'Inventaire) avant A. Sans cette attente, que seul le nouvel
        # essai avait, un soin sur deux restait sans effet : ganon15, J2, 15 echecs sur 30, toujours suivis
        # d'une reussite, et aucun Durian consomme par les echecs (30 -> 18 apres 24 essais).
        time.sleep(0.6)
        if getattr(self, "heal_failures", 0) > 0:
            # Nouvel essai apres un soin sans effet : ecran du menu.
            self.capture_async(f"soin{self.heals:02d}_menu")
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
        self.heal_from = self.heal_peak = hp
        self.wait_until = self.healed_at + 0.3
        self.log(f"soin n.{self.heals} : vie {hp}/{self.hp_max} -> {self.pilot.hp.get(self.pilot.target, ('?',))[0]} "
                 "(message HP envoye une fois par seconde)")

    def melee(self, sample, enemy, anim, anim_at, distance, now, hp):
        """Corps a corps verrouille (ZL) : a chaque animation --melee-anims annoncee (EAS), esquive ou parade
        apres un delai, puis Y repete pendant --flurry s (deluge si l'esquive est parfaite).

        Les types (saut de cote, salto arriere, parade ou attaque directe) et les delais sont essayes tour
        a tour. Une baisse de vie peut aussi venir du partenaire. Le relais journalise l'auteur de l'annonce."""
        self.cancel()
        if self.melee_try and now - self.melee_try[0] >= MELEE_WINDOW:
            at, kind, delay, life0, hp0 = self.melee_try
            dealt = life0 - enemy.life if enemy.life >= 0 else 0
            hurt = hp is not None and hp0 is not None and hp < hp0
            stats = self.melee_stats.setdefault((kind, delay), [0, 0, 0])
            stats[0] += 1
            stats[1] += dealt > 0
            stats[2] += hurt
            self.melee_try = None
            self.log(f"bilan {kind} delai {delay:.2f} s : baisse {dealt}, coup recu {'oui' if hurt else 'non'} | "
                     + " ".join(f"{k}@{d:.2f}={s[0]}/{s[1]}/{s[2]}" for (k, d), s in sorted(self.melee_stats.items())))
        if now < self.flurry_until:
            if now < self.flurry_from:
                return
            lx = ly = 0.0
            if distance > 2.5:
                px, _, pz = sample.player
                lx, ly = move_stick(sample, enemy.position[0] - px, enemy.position[2] - pz)
            if distance > MELEE_REACH:
                self.swing_pressed = False
                self.swing_at = now
            elif now >= self.swing_at:
                self.swing_pressed = not self.swing_pressed
                self.swing_at = now + (MELEE_PRESS if self.swing_pressed else MELEE_RELEASE)
            buttons = ZL | (Y_BUTTON if self.swing_pressed else 0)
            self.pilot.pad(buttons, lx=lx * STICK, ly=ly * STICK, ms=120)
            if self.melee_snap_at and now >= self.melee_snap_at and self.melee_try:
                self.melee_snap_at = None
                self.capture_async(f"{self.melee_try[1]}{self.melee_tries:02d}_{anim}_{distance:.0f}m")
            return
        every = getattr(self.args, "melee_every", 0.0)
        if (self.melee_plan is None and every > 0 and anim == "?" and self.args.melee_anims
                and distance < self.args.dodge_range and now >= getattr(self, "melee_next", 0.0)):
            # Ennemi sans animation annoncee (EAS) : attaque periodique, comme apres une annonce.
            self.melee_next = now + every
            anim, anim_at = self.args.melee_anims[0], now
        if (self.melee_plan is None and anim in self.args.melee_anims and anim_at != self.melee_cycle
                and now - anim_at < 1.5 and distance < self.args.dodge_range):
            self.melee_cycle = anim_at
            kinds, delays = self.args.dodge_kinds, self.args.dodge_delays
            i = self.melee_tries
            kind, delay = kinds[i % len(kinds)], delays[(i // len(kinds)) % len(delays)]
            self.melee_tries += 1
            self.melee_plan = (anim_at + delay, kind, delay)
        if self.melee_plan is not None:
            at, kind, delay = self.melee_plan
            if now < at:
                self.pilot.pad(ZL, ms=200)
                return
            if kind == "strike":
                self.pilot.pad(ZL, ms=100)          # ouverture (rebond) : directement les coups
            elif kind == "parry":
                self.pilot.pad(ZL | A_BUTTON, ms=200)
            elif kind == "back":
                self.pilot.pad(ZL | X_BUTTON, lx=0, ly=-STICK, ms=200)
            else:
                side = 1 if self.melee_tries % 2 else -1
                self.pilot.pad(ZL | X_BUTTON, lx=side * STICK, ly=0, ms=200)
            self.melee_plan = None
            self.melee_try = (now, kind, delay, enemy.life, hp)
            self.flurry_from = now + (0.0 if kind == "strike" else 0.5)
            self.flurry_until = min(self.flurry_from + self.args.flurry, now + MELEE_WINDOW)
            self.swing_at = self.flurry_from
            self.swing_pressed = False
            self.melee_snap_at = now + 0.9 if self.snaps < self.args.snap else None
            self.log(f"{kind} n.{self.melee_tries} pendant {anim} a {distance:.1f} m, {now - anim_at:.2f} s apres l'annonce")
            return
        # Verrouillage : camera tournee vers la cible, puis ZL maintenu (Link face a la cible, bouclier pret).
        aim = sample.project(enemy.position)
        if aim is None or aim[2] is None:
            self.pilot.pad(CAMERA_STICK, lx=STICK, ly=0, ms=120)
            return
        yaw, pitch, screen = aim
        if abs(screen[0]) > 0.35:
            self.pilot.pad(CAMERA_STICK, lx=rate_stick(yaw, self.args.rate_gain) * STICK, ly=0, ms=100)
            return
        self.pilot.pad(ZL, ms=200)
        if now - self.last_status > 3.0:
            self.last_status = now
            self.log(f"garde {anim} a {distance:.1f} m")

    def log(self, text):
        self.pilot.log(f"combat : {text}")

    def cancel(self):
        if self.drawn:
            # Le module annule l'armement de la Bete avec ZR+B. FIRE libererait une fleche, meme hors cible.
            beast = self.target == BEAST_KEY or self.weak_key in WEAK_KEYS
            self.pilot.pad(GUARD if beast else GUARD | FIRE, ms=250)
            self.drawn = False

    def spur(self, flat, now):
        """A (eperon) toutes les 1,5 s quand la cible est loin : a cheval, la monture accelere ; a pied, A ne
        fait rien sans objet ni PNJ a portee. Seulement pour la Bete (--weak-near), cible lointaine."""
        if self.weak_near <= 0 or flat <= SPUR_DISTANCE or now - getattr(self, "last_spur", 0.0) < 1.5:
            return 0
        self.last_spur = now
        return A_BUTTON

    def approach(self, sample, enemy, now):
        """Se rapprocher de la cible au-dela de --keep MAX, sans viser (aucun point faible allume)."""
        px, pz = sample.player[0], sample.player[2]
        dx, dz = enemy.position[0] - px, enemy.position[2] - pz
        flat = math.hypot(dx, dz)
        if flat <= self.args.keep[1]:
            self.pilot.pad(0, ms=150)
            return False
        lx, ly = move_stick(sample, dx, dz)
        self.pilot.pad(self.spur(flat, now), lx=lx * STICK, ly=ly * STICK, ms=250)
        if now - self.last_log > 2:
            self.last_log = now
            self.log(f"approche : {flat:.1f} m de la cible, joueur ({px:.1f}, {pz:.1f})")
        return True

    def active_weak_points(self, sample):
        """Points faibles allumes de la Bete d'apres le module (champs Q et K) : [(indice, position)].
        Masque inconnu (-1) ou vide : aucun, pour ne pas tirer sur un point eteint ou sur le corps."""
        if sample.weak_mask <= 0 or not sample.weak_points:
            return []
        active = []
        for index, position in sample.weak_points:
            if self.weak_choices and index not in self.weak_choices:
                continue
            bit = 31 if index == 17 else index
            if index <= 17 and sample.weak_mask & (1 << bit):
                active.append((index, position))
        return active

    def weak_point(self, sample, target):
        """Bete du Fleau : la vie ne baisse que sur ses points faibles (8 coups d'un point chacun).
        Avec les champs Q/K du module : le point allume le plus proche de l'axe de la camera (moins de
        rotation), a egalite le plus proche du joueur. Sinon, --weak-near : ennemi publie a part pres de la cible."""
        active = self.active_weak_points(sample) if target.key == BEAST_KEY else []
        if active:
            within = getattr(self.args, "fire_within", 0.0)
            if within > 0:
                # Ne pas coller le joueur sous un oeil qui reste hors de portee meme a la distance minimale.
                near = self.args.keep[0]
                reachable = [item for item in active
                             if math.hypot(near, item[1][1] - sample.player[1]) <= within]
                if reachable:
                    active = reachable
        flank = getattr(self.args, "beast_flank", False)
        if active and (getattr(self.args, "orbit", 0.0) or flank):
            # Garder le point vise tant qu'il reste allume et atteignable pour stabiliser le placement.
            current = self.weak_key
            for index, position in active:
                if current is not None and WEAK_KEY_BASE + index == current:
                    return Enemy(current, position, target.life, target.max_life)
            if flank:
                near, far = self.args.keep
                options = []
                for item in active:
                    plan = plan_flank(sample.player, item[1], target.position, near, far, self.args.fire_within,
                                      preferred_turn(item[0]))
                    if plan is not None:
                        options.append((plan.gap, item))
                if options:
                    index, position = min(options)[1]
                    return Enemy(WEAK_KEY_BASE + index, position, target.life, target.max_life)
            index, position = min(active, key=lambda item: math.dist(sample.player, item[1]))
            return Enemy(WEAK_KEY_BASE + index, position, target.life, target.max_life)
        if active:
            def cost(item):
                projected = sample.project(item[1])
                off_axis = math.hypot(projected[0], projected[1]) if projected else 10.0   # angles lacet/tangage
                # Corps actif (bit 0x2, module apres ganon16) d'abord : l'oeil allume n'est peut-etre touchable qu'ouvert.
                inactive = bool(sample.weak_active) and item[0] not in sample.weak_active
                return (inactive, off_axis, math.dist(sample.player, item[1]))
            index, position = min(active, key=cost)
            return Enemy(WEAK_KEY_BASE + index, position, target.life, target.max_life)
        if target.key == BEAST_KEY and self.weak_unlit and sample.weak_points and target.life > 0:
            # Essai explicite (--weak-unlit) : aucun point publie comme allume ; on vise quand meme un corps
            # WeakPointNN (jamais le corps de la Bete) pour savoir si le jeu compte la touche (vie 8 -> 7).
            def cost_unlit(item):
                projected = sample.project(item[1])
                off_axis = math.hypot(projected[0], projected[1]) if projected else 10.0
                return (off_axis, math.dist(sample.player, item[1]))
            candidates = [item for item in sample.weak_points if item[0] <= 17]
            if candidates:
                index, position = min(candidates, key=cost_unlit)
                return Enemy(WEAK_KEY_BASE + index, position, target.life, target.max_life)
        if target.key == BEAST_KEY and (sample.weak_mask >= 0 or self.weak_choices):
            if not active and sample.us - getattr(self, "weak_quiet_log", 0) > 5_000_000:
                self.weak_quiet_log = sample.us
                self.log(f"aucun point faible allume (masque {sample.weak_mask:08x}, {sample.weak_events} sequences) : pas de tir")
            return NO_SHOT
        if self.weak_near <= 0:
            return NO_SHOT if target.key == BEAST_KEY else None
        near = [e for e in sample.enemies
                if e.key != target.key and math.dist(e.position, target.position) <= self.weak_near]
        if not near:
            return None
        return min(near, key=lambda e: math.dist(sample.player, e.position))

    def place_for_beast_eye(self, sample, enemy, now):
        holding = self.flank_ready and self.flank_key == enemy.key and not self.misses_in_row
        self.flank_ready = False
        near, far = self.args.keep
        placement = (sample.player, enemy.position, self.beast_center, near, far, self.args.fire_within)
        if self.flank_key != enemy.key:
            self.flank_key = enemy.key
            self.flank_sector = 0
            self.flank_progress = (now, math.inf)
            preferred = preferred_turn(enemy.key - WEAK_KEY_BASE)
            if preferred:
                self.flank_turns = (preferred, 0, 40, -40, 65)
            else:
                # Aux yeux sans poste mesure, essayer d'abord le poste exterieur le plus proche.
                sectors = (0, 40, -40, 65, -65)
                plans = {turn: plan_flank(*placement, turn) for turn in sectors}
                self.flank_turns = tuple(sorted(sectors, key=lambda turn: plans[turn].gap if plans[turn] else math.inf))
        if self.misses_in_row:
            self.misses_in_row = 0
            self.flank_sector += 1
            self.flank_progress = (now, math.inf)
        turn = self.flank_turns[self.flank_sector % len(self.flank_turns)]
        plan = plan_flank(*placement, turn, settled=holding)
        if plan is None:
            return False, None
        if plan.move is None:
            self.flank_ready = True
            return True, None
        since, best = self.flank_progress
        if plan.gap < best - 1.5:
            self.flank_progress = (now, plan.gap)
        elif now - since > 8.0:
            self.flank_sector += 1
            self.flank_progress = (now, math.inf)
            self.log(f"contournement : changement de secteur pour l'oeil {enemy.key - WEAK_KEY_BASE:02d}")
        return False, plan.move

    def pick(self, sample):
        if self.target is not None:
            found = next((enemy for enemy in sample.enemies if enemy.key == self.target), None)
            if found is None and self.target == BEAST_KEY and sample.weak_points and self.weak_near > 0:
                # Bete au-dela du rayon des ennemis publies (120 m) : ses points faibles (K) restent publies
                # a toute distance. Cible provisoire a leur centre pour l'approche ; vie inconnue (-1),
                # donc aucune touche n'est comptee tant que l'ennemi n'est pas publie.
                points = [position for _, position in sample.weak_points]
                center = tuple(sum(axis) / len(points) for axis in zip(*points))
                found = Enemy(self.target, center, -1, -1)
            return found
        alive = [e for e in sample.enemies if e.life != 0]
        if not alive:
            return None
        return min(alive, key=lambda e: math.dist(sample.player, e.position))

    def note_boss_seq(self, sample, now):
        """Sequence du boss lue dans la telemetrie (S) : meme table que les annonces EAS des ennemis ordinaires.
        Les boss proteges (Ganon, Fleaux) gardent leurs animations locales et n'ont pas d'annonce EAS."""
        if not sample.boss_seq:
            return
        key, count, name = sample.boss_seq
        if count != self.boss_seq_count:
            self.boss_seq_count = count
            previous = self.pilot.enemy_anims.get(f"{key:08x}", ("?", 0.0))[0]
            self.pilot.enemy_anims[f"{key:08x}"] = (name, now)
            self.log(f"animation du boss {key:x} : {name} (n.{count})")
            parry_try = getattr(self, "parry_try", None)
            anims = getattr(self.args, "parry_anims", ())
            if parry_try and previous in anims and name not in anims:
                # Le rayon touche 5 a 7 images apres le debut d'Attack_Eye_End (essai ganon13) : une perte de vie
                # pendant le laser signe une parade ratee.
                result = "rate, rayon encaisse" if getattr(self, "parry_hit", False) else "REUSSIE ?"
                self.log(f"parade n.{parry_try[0]} ({parry_try[1]}) : {result}, suite {name}")
                self.parry_try = None

    def note_frames(self, sample):
        """Horloge en images (champ F) : impact subi et A de parade, comptes depuis le debut de la sequence du boss."""
        if not sample.frames:
            return
        frame, start, hit, amount, life, parried = sample.frames
        anim = self.pilot.enemy_anims.get(f"{sample.boss_seq[0]:08x}", ("?", 0.0))[0] if sample.boss_seq else "?"
        last_hit, last_parry = getattr(self, "frame_marks", (None, None))
        if last_hit is not None and hit != last_hit:
            self.log(f"perte de {amount} quarts (vie {life}) a l'image +{hit - start} de {anim}")
            # Seul le rayon compte : il touche pendant Attack_Eye_End. Une autre attaque pendant la charge
            # (ganon14, parade n.1 de J1 : 8 quarts a l'image +18) ne dit rien de la parade.
            if anim in getattr(self.args, "parry_anims", ()) and "_End" in anim:
                self.parry_hit = True
        if last_parry is not None and parried != last_parry:
            self.log(f"A de parade a l'image +{parried - start} de {anim}")
        self.frame_marks = (hit, parried)

    def parry(self, anim, anim_at, distance, now):
        """Laser : arc relache, ZL tenu (verrouillage et bouclier), A une fois sur deux a chaque releve
        (~0,2 s) pendant --parry-window s apres le debut de l'animation."""
        # Attack_Eye_End prolonge le laser commence par Attack_Eye_Start : meme parade, pas de nouveau cycle.
        if self.parry_cycle != anim_at and "_End" not in anim:
            self.parry_cycle = anim_at
            self.parries += 1
            self.parry_hit = False
            self.parry_pressed = False
            self.parry_snaps_at = []
            self.cancel()
            self.aligned = 0
            # Arc en main, Link ne leve pas le bouclier (essai ganon11, captures de la parade n.1) : Y sort
            # l'arme de corps a corps avant ZL. ZR rebandera l'arc apres la fenetre.
            # Le Y envoye aussitot apres la fleche relachee etait perdu : le module annule la visee (ZR+B,
            # 350 ms) et avale toute commande pendant ce temps (meme piege que open_inventory). L'arc restait
            # en main et ZL ne levait pas le bouclier (ganon11 a ganon13 : aucune parade sur 40 lasers).
            self.pilot.pad(0, ms=100)
            time.sleep(0.8)
            self.pilot.pad(Y_BUTTON, ms=150)
            time.sleep(0.6)
            self.log(f"parade n.{self.parries} : {anim} a {distance:.1f} m (arme sortie par Y)")
            if self.parries <= getattr(self.args, "parry_snaps", 0):
                # Captures pendant la parade (bouclier leve ? rayon renvoye ?) : 1, 3, 5 et 7 s apres l'annonce.
                self.parry_snaps_at = [anim_at + t for t in (1.0, 3.0, 5.0, 7.0)]
        if ("_End" in anim and getattr(self, "parry_end_snapped", None) != self.parries
                and self.parries <= getattr(self.args, "parry_end_snaps", 0)):
            # Debut de la fin du laser vu 0 a 2 images en retard ; la copie d'ecran part ~0,4 s apres : bouclier,
            # rayon et renvoi eventuel autour de l'impact (+5..+9 images).
            self.parry_end_snapped = self.parries
            self.capture_async(f"parade{self.parries:02d}_fin")
        snaps = getattr(self, "parry_snaps_at", [])
        if snaps and now >= snaps[0]:
            snaps.pop(0)
            self.capture_async(f"parade{self.parries:02d}_{now - anim_at:04.1f}s")
        frames = getattr(self.args, "parry_frames", None) or getattr(self.args, "parry_lead", None)
        if frames:
            # A ajoute par le module (bit 40 de PAD) a l'image voulue apres le debut de la sequence : le jeu
            # ralentit sous 30 images/s, un delai en secondes ne vise pas la meme image d'un laser a l'autre.
            # ZL est envoye pour 400 ms, plus que l'intervalle des releves (~155 ms) : le bouclier ne retombe pas.
            # Le module compte depuis la derniere sequence du boss. Attack_Eye_Start dure 112 images et le rayon
            # touche a +5..+7 d'Attack_Eye_End (ganon13) : le bit 40 n'est envoye qu'a partir de --parry-arm
            # images dans Start, puis pendant End ; l'image visee se compte alors depuis le debut d'End, que le
            # pilote voie ce changement a temps ou non.
            leads = getattr(self.args, "parry_lead", None)
            if leads:
                # Impact du rayon a round(0,2156 d - 0,126) images d'Attack_Eye_End, d en metres (18 lasers de
                # ganon13, 22 a 40 m, aucun ecart) : A vise --parry-lead images avant cet impact.
                lead = leads[(self.parries - 1) % len(leads)]
                frame = max(1, laser_impact_frame(distance) - lead)
                label = f"{lead} image(s) avant l'impact prevu"
            else:
                frame = frames[(self.parries - 1) % len(frames)]
                label = f"image +{frame} d'Attack_Eye_End"
            if getattr(self, "parry_try", None) is None or self.parry_try[0] != self.parries:
                self.parry_try = (self.parries, label)
                self.log(f"parade n.{self.parries} : A prevu a l'image +{frame} de la fin du laser ({label}, {distance:.1f} m)")
            clock = self.previous.frames if self.previous is not None else ()
            armed = "_End" in anim or (clock and clock[0] - clock[1] >= getattr(self.args, "parry_arm", 100))
            self.pilot.pad(ZL | (PARRY_FRAME if armed else 0), lx=frame if armed else 0, ms=400)
            return
        delays = getattr(self.args, "parry_delays", None)
        if delays:
            # Un seul appui par laser, au delai essaye pour ce cycle (balayage : le rayon part 5 a 7 s apres
            # Attack_Eye_Start a 12-14 images/s, essai ganon11). Entre-temps, ZL seul : bouclier leve.
            delay = delays[(self.parries - 1) % len(delays)]
            press = not getattr(self, "parry_pressed", False) and now - anim_at >= delay
            if press:
                self.parry_pressed = True
                self.parry_try = (self.parries, f"delai {delay:.2f} s")
                self.log(f"parade n.{self.parries} : A a {now - anim_at:.2f} s (delai {delay:.2f})")
            self.pilot.pad(ZL | (A_BUTTON if press else 0), ms=400)
            return
        self.parry_press = not self.parry_press
        self.pilot.pad(ZL | (A_BUTTON if self.parry_press else 0), ms=400)

    def observe_shot(self, sample, enemy, now):
        if (self.pending and enemy is not None and 0 <= enemy.life < self.pending[1]
                and (self.pending_eye is None or enemy.key == BEAST_KEY)):
            # Les PV et l'index de collision peuvent arriver a une image d'ecart.
            # Une baisse appliquee par le partenaire ne produit pas cet appel local du jeu.
            proven = self.pending_eye is None
            if self.pending_eye is not None:
                index, calls = self.pending_eye
                masks = sample.weak_damage_masks
                bit_removed = not masks or (masks[1] != 0xffffffff and not masks[1] & (1 << index))
                proven = sample.weak_calls > calls and sample.weak_last == index and bit_removed
            if proven:
                self.hits += 1
                self.misses_in_row = 0
                self.log(f"TOUCHE n.{self.hits} : vie {self.pending[1]} -> {enemy.life}/{enemy.max_life} "
                         f"(tir n.{self.shots}, {self.pending[2]:.1f} m, horloge {time.time_ns() // 1_000} us)")
                self.pending = None
                self.pending_eye = None
        if self.pending and now - self.pending[0] > 1.6:
            # Pas de correction automatique : un manque peut venir d'un drone ou d'un bouclier de vent,
            # pas seulement de la visee (essai aim1 : touches et manques a ecarts egaux).
            self.misses_in_row += 1
            self.log(f"manque (tir n.{self.shots}, {self.pending[2]:.1f} m, ecart {self.pending[3]})")
            self.pending = None
            self.pending_eye = None

    def update(self, sample, now):
        previous, self.previous = self.previous, sample
        self.note_boss_seq(sample, now)
        self.note_frames(sample)
        if sample.busy or not sample.view:
            self.cancel()
            self.aligned = 0
            # Le dernier tir peut ouvrir la scene de fin dans la meme image.
            # Lire le resultat indexe sans envoyer de nouvelle commande de combat.
            if self.pending_eye is not None:
                enemy = self.pick(sample)
                if enemy is not None and enemy.key == BEAST_KEY and enemy.life == 0:
                    self.last_life = 0
                self.observe_shot(sample, enemy, now)
            return
        enemy = self.pick(sample)
        if enemy is None:
            self.cancel()
            self.track = None
            if self.pending_eye is not None:
                self.observe_shot(sample, None, now)
            if now - self.last_log > 3:
                self.last_log = now
                self.log("cible absente du releve")
            return

        # Vie et resultat du dernier tir.
        if self.last_life is not None and 0 <= enemy.life < self.last_life:
            if self.pending is None and self.melee_try and now - self.melee_try[0] < MELEE_WINDOW:
                self.melee_hits += 1
                self.log(f"BAISSE n.{self.melee_hits} pendant la fenetre de melee : vie {self.last_life} -> {enemy.life}/{enemy.max_life} "
                         f"({self.melee_try[1]}, delai {self.melee_try[2]:.2f} s)")
            elif self.pending is None:
                # Baisse sans tir en vol : coup du partenaire (ou autre source), pas compte ici.
                self.log(f"vie {self.last_life} -> {enemy.life}/{enemy.max_life} sans tir en vol (partenaire ?)")
        self.observe_shot(sample, enemy, now)
        self.last_life = enemy.life
        if enemy.life == 0:
            self.cancel()
            self.pilot.pad(0, ms=150)
            return

        # Bete : le jeu a demande l'indice d'un corps (fleche arrivee sur un corps de la Bete ?).
        last_calls = getattr(self, "last_weak_calls", -1)
        if sample.weak_calls >= 0 and last_calls >= 0 and sample.weak_calls > last_calls:
            self.log(f"jeu : indice de point faible demande {sample.weak_calls - last_calls} fois, dernier {sample.weak_last} "
                     f"(tir en vol : {'oui' if self.pending else 'non'}, vie {enemy.life}/{enemy.max_life})")
        self.last_weak_calls = sample.weak_calls
        if sample.weak_damage_masks != self.last_damage_masks:
            self.last_damage_masks = sample.weak_damage_masks
            if self.last_damage_masks and enemy.key == BEAST_KEY:
                first, second = self.last_damage_masks
                self.log(f"masques natifs DamageNN {first:08x}/{second:08x}, vie {enemy.life}/{enemy.max_life}")

        # Suivi : vitesse et teleportation.
        warped = False
        if sample.weak_mask != getattr(self, "last_weak_mask", -2):
            if sample.weak_mask >= 0:
                lit = [("Last" if i == 31 else f"{i:02d}") for i in range(32) if sample.weak_mask & (1 << i)]
                self.log(f"points faibles allumes : {', '.join(lit) or 'aucun'} (masque {sample.weak_mask:08x}, "
                         f"{sample.weak_events} sequences, vie de la cible {enemy.life}/{enemy.max_life})")
            self.last_weak_mask = sample.weak_mask
        weak = self.weak_point(sample, enemy)
        if weak is NO_SHOT:
            # Bete publiee mais aucun point faible allume : arc relache, pas de fleche sur le corps ;
            # on continue de s'approcher (ganon16 : J1 restait a 390 m sans bouger).
            self.cancel()
            self.aligned = 0
            self.weak_key = None
            self.track = None
            self.velocity = (0.0, 0.0, 0.0)
            if ((self.weak_choices or self.flank_ready)
                    and math.dist(sample.player, enemy.position) < 70):
                # Attendre au poste exterieur. Revenir au corps pendant chaque fermeture coute un contournement.
                self.pilot.pad(0, ms=150)
            else:
                self.approach(sample, enemy, now)
            return
        if weak is not None:
            if weak.key != self.weak_key:
                self.weak_key = weak.key
                self.aligned = 0
                self.track = None
                self.velocity = (0.0, 0.0, 0.0)
                name = (f"WeakPoint{weak.key - WEAK_KEY_BASE:02d}" if weak.key - WEAK_KEY_BASE < 17 else "WeakPointLast") \
                    if weak.key in WEAK_KEYS else f"{weak.key:x}"
                active = (weak.key - WEAK_KEY_BASE) in sample.weak_active if weak.key in WEAK_KEYS else False
                self.log(f"point faible vise : {name}{' (corps actif)' if active else ''} a "
                         f"{math.dist(weak.position, enemy.position):.1f} m de la cible, "
                         f"{math.dist(weak.position, sample.player):.1f} m du joueur, hauteur {weak.position[1] - sample.player[1]:+.1f} m")
            # On vise le point faible ; la vie suivie reste celle de la cible.
            self.beast_center = enemy.position
            enemy = replace(weak, life=enemy.life, max_life=enemy.max_life)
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
            self.melee_plan = None
            self.flurry_until = 0.0
            self.melee_snap_at = None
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
            heal_from = getattr(self, "heal_from", None)
            if heal_from is not None:
                self.heal_peak = max(self.heal_peak, hp)
                if now - self.healed_at > 6:
                    self.heal_from = None
                    if self.heal_peak > heal_from:
                        self.heal_failures = 0
                    elif getattr(self, "heal_failures", 0) + 1 < 2:
                        # Un echec isole : menu non ouvert pendant une decharge ou une animation de Ganon (essais
                        # ganon11 et ganon12 : soins arretes des le premier echec, curseur pourtant sur le Durian).
                        self.heal_failures = getattr(self, "heal_failures", 0) + 1
                        self.log(f"soin sans effet (vie {heal_from} -> {self.heal_peak}) : nouvel essai au prochain seuil")
                    else:
                        # Curseur du menu pas sur un aliment : A agit sur autre chose (essai aim8 : armure
                        # retiree). Deux echecs de suite : plus aucun soin par le menu dans cet essai.
                        self.heal_broken = True
                        self.log(f"soin sans effet (vie {heal_from} -> {self.heal_peak}) : soins arretes, curseur a preparer")
            # Laser de Ganon : ni esquive ni menu pendant la fin du laser, la parade est chronometree en images
            # (essai ganon13 : l'esquive a 2 quarts remplacait la parade n.8).
            in_parry = anim in getattr(self.args, "parry_anims", ())
            if (hp <= self.args.heal_below * self.hp_max and self.heals < self.args.heals
                    and not getattr(self, "heal_broken", False)
                    and now - self.healed_at > 8 and not (in_parry and "_End" in anim)):
                self.heal(hp)
                return
            low = hp <= self.args.dodge_below * self.hp_max
            # rdn26 (Fleau du Feu) : les coups de 12-15 quarts suivent Warp_Appear, Attack_* et FireBall.
            if (low and not in_parry and anim.startswith(tuple(self.args.dodge_anims)) and now - anim_at < 2.0
                    and now - getattr(self, "dodged_at", 0) > 2.5):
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

        parry_anims = getattr(self.args, "parry_anims", ())
        if anim in parry_anims and now - anim_at < getattr(self.args, "parry_window", 6.0):
            self.parry(anim, anim_at, distance, now)
            return

        melee = getattr(self.args, "melee", False)
        # Arc casse : plus aucun arc dans les objets portes (WPN) depuis 3 s alors que le flux est vivant.
        carried = getattr(self.pilot, "carried", {}).get(self.pilot.target, {})
        alive, bow = carries_bow(carried, now)
        beast_eye = enemy.key in WEAK_KEYS
        flank = beast_eye and getattr(self.args, "beast_flank", False)
        if beast_eye:
            bow = any(crc == LIGHT_BOW_CRC and now - at <= 2.0 for crc, at in carried.values())
        if melee:
            pass
        elif alive and not bow:
            if self.bow_lost_at is None:
                self.bow_lost_at = now
            elif now - self.bow_lost_at > 3.0 and self.bow_changes < self.args.bow_changes:
                self.change_bow()
                return
        else:
            self.bow_lost_at = None

        # Position : rester entre keep[0] et keep[1] m, dans l'arene si elle est donnee.
        near, far = self.args.keep
        return_to_arena = None
        if self.args.arena:
            cx, cz, radius = self.args.arena
            off = math.hypot(px - cx, pz - cz)
            if off > radius:
                return_to_arena = (cx - px, cz - pz)
        move = None
        within = getattr(self.args, "fire_within", 0.0) if enemy.key in WEAK_KEYS else 0.0
        out_of_range = within > 0 and distance > within
        orbit = getattr(self.args, "orbit", 0.0) if enemy.key in WEAK_KEYS else 0.0
        clear_angle = True
        if flank:
            clear_angle, move = self.place_for_beast_eye(sample, enemy, now)
        elif orbit:
            # Bete (--orbit) : tirer depuis un angle donne autour du point vise ; apres deux manques de suite,
            # +orbit degres. Hypothese ganon16/17 : l'oeil n'est touchable que du cote ou il est tourne.
            # ganon17 : deux touches sur le point 00 apres changement d'angle (pas de 60 degres depuis la position
            # du joueur). Le centre de l'acteur de la Bete ne donne pas la face de l'oeil (essai suivant : aucune).
            face = None
            if getattr(self.args, "face", False):
                rot = dict(sample.weak_rot).get(enemy.key - WEAK_KEY_BASE)
                center = getattr(self, "beast_center", None)
                if rot is not None and center is not None:
                    face = eye_normal(rot, enemy.position, center)
            if getattr(self, "orbit_key", None) != enemy.key:
                self.orbit_key = enemy.key
                self.orbit_step = 0
                self.orbit_base = math.atan2(px - enemy.position[0], pz - enemy.position[2])
                self.orbit_face = face is not None
                if face is not None:
                    # --face : partir de la face de l'oeil (axe local du corps le plus aligne avec centre -> point).
                    normal, axis, dots = face
                    self.orbit_base = math.atan2(normal[0], normal[2])
                    self.log(f"face de l'oeil {enemy.key - WEAK_KEY_BASE:02d} : axe {axis}, normale "
                             f"({normal[0]:+.2f}, {normal[1]:+.2f}, {normal[2]:+.2f}), alignements "
                             f"{', '.join(f'{d:+.2f}' for d in dots)}")
                self.orbit_progress = (now, math.inf)
            if self.misses_in_row >= 2:
                self.misses_in_row = 0
                self.orbit_step += 1
                self.orbit_progress = (now, math.inf)
                self.log(f"orbite : pas {self.orbit_step} autour de {enemy.key - WEAK_KEY_BASE:02d}")
            angle = self.orbit_base + orbit_offset(self.orbit_step, getattr(self, "orbit_face", False)) * math.radians(orbit)
            radius = (near + far) / 2
            spot = (enemy.position[0] + radius * math.sin(angle), enemy.position[2] + radius * math.cos(angle))
            gap = math.hypot(spot[0] - px, spot[1] - pz)
            since, best = self.orbit_progress
            if gap < best - 2.0:
                self.orbit_progress = (now, gap)
            elif now - since > 8.0:
                gap = 0.0   # bloque (patte, relief) : on peut tenter d'ici si le point est a portee
            if gap > 4.0:
                move = (spot[0] - px, spot[1] - pz)
        elif flat > far:
            move = (enemy.position[0] - px, enemy.position[2] - pz)
        elif flat < near and not (getattr(self.args, "bomb_reach", 0.0) > 0
                                  and anim in getattr(self.args, "bomb_anims", ())
                                  and now - anim_at < getattr(self.args, "bomb_window", 4.0)):
            # (pas de recul pendant la fenetre de bombe : --bomb-reach rapproche le joueur)
            move = (px - enemy.position[0], pz - enemy.position[2])
        if out_of_range and flat > 8.0 and not flank:
            # Aucune touche au-dela de 25 m dans ganon16-18. Se rapprocher du point lui-meme, y compris en hauteur.
            move = (enemy.position[0] - px, enemy.position[2] - pz)
        if move is not None and melee and (self.melee_plan or now < self.flurry_until):
            move = None   # esquive ou deluge en cours : ne pas les interrompre par un deplacement
        bomb_window = getattr(self.args, "bomb_window", 4.0)
        bomb_rush = (getattr(self.args, "bomb_reach", 0.0) > 0 and anim in getattr(self.args, "bomb_anims", ())
                     and now - anim_at < bomb_window)
        if bomb_rush:
            # rdn30 : seconde phase, la grosse boule de feu se charge au-dessus des coins (+-25, +-25), hors du
            # cercle --arena ; l'approche de --bomb-reach passe avant le retour dans l'arene.
            return_to_arena = None
        if return_to_arena is not None:
            self.melee_plan = None
            self.flurry_until = 0.0
            move = return_to_arena
        if move is not None:
            self.cancel()
            self.aligned = 0
            lx, ly = move_stick(sample, *move)
            self.pilot.pad(self.spur(flat, now), lx=lx * STICK, ly=ly * STICK, ms=250)
            if now - self.last_log > 2:
                self.last_log = now
                self.log(f"placement : {flat:.1f} m de la cible, joueur ({px:.1f}, {pz:.1f})")
            return

        if melee:
            if (anim, anim_at) != self.seen_anim:
                self.seen_anim = (anim, anim_at)
                self.log(f"animation {anim} a {distance:.1f} m (vie {enemy.life})")
            self.melee(sample, enemy, anim, anim_at, distance, now, hp)
            return
        if self.shots >= self.args.shots or out_of_range or not clear_angle:
            self.cancel()
            self.aligned = 0
            return
        if not self.drawn:
            self.pilot.pad(GUARD | ZR, ms=190)
            self.drawn = True
            self.aligned = 0
            self.wait_until = now + 0.35
            return
        swap_after = getattr(self.args, "swap_after", 0)
        if swap_after and self.bow_shots >= swap_after and self.swaps < self.args.bow_changes:
            self.quick_swap()
            return
        # Seconde phase a fleches explosives (Fleau du Feu : barriere de feu a mi-vie, les fleches normales
        # ne touchent plus ; essai aim6). Sous --bomb-below, fleches explosives et tir seulement pendant
        # les animations --bomb-anims (la grosse boule de feu en charge).
        bomb_below = getattr(self.args, "bomb_below", 0.0)
        # --bomb-always : fleches explosives des le depart, sans fenetre d'animation (sentinelles de Rudania,
        # vie illisible, degats de bombe x50).
        bomb_always = getattr(self.args, "bomb_always", False)
        bomb_phase = bomb_always or (bomb_below > 0 and enemy.max_life > 0 and enemy.life <= bomb_below * enemy.max_life)
        remote = getattr(self.args, "bomb_mode", "arrow") == "remote"
        if not remote and bomb_phase != bool(self.arrow_index):
            self.switch_arrows(1 if bomb_phase else -1)
            return
        in_window = anim in getattr(self.args, "bomb_anims", ()) and now - anim_at < getattr(self.args, "bomb_window", 4.0)
        hold_fire = bomb_phase and not in_window and not bomb_always
        if remote and bomb_phase:
            # Bombe telecommandee (rune choisie a la roue avant l'essai) : une par cycle, lancee face a la cible
            # pendant la charge de la grosse boule de feu (aspiration), detonnee apres un delai variable.
            # Tir a l'arc seulement pendant les animations ou la barriere est tombee : etourdi au sol apres la
            # bombe (DownWait, essai aim6 : 12 s) ou attaques de premiere phase. Pas pendant DownRecover.
            vulnerable = getattr(self.args, "fire_anims", ())
            hold_fire = not (anim in vulnerable or (anim.startswith("Down") and anim != "DownRecover"))
            reach = getattr(self.args, "bomb_reach", 0.0)
            if in_window and self.bomb_cycle != anim_at and reach > 0 and distance > reach:
                # rdn28 : bombes lancees a 21-29 m, trop loin de l'aspiration, sans effet. S'approcher en courant.
                self.cancel()
                self.aligned = 0
                lx, ly = move_stick(sample, enemy.position[0] - px, enemy.position[2] - pz)
                self.pilot.pad(0x2, lx=lx * STICK, ly=ly * STICK, ms=300)
                if now - self.last_log > 1:
                    self.last_log = now
                    self.log(f"bombe : approche pendant {anim}, {distance:.1f} m")
                return
            if in_window and self.bomb_cycle != anim_at:
                aim = sample.project(enemy.position)
                if aim is not None and aim[2] is not None and abs(aim[0]) < 0.12:
                    self.throw_bomb(anim_at, distance)
                    return

        # Point vise : anticipation (temps de vol ~ distance / vitesse de fleche) et chute.
        flight = distance / self.args.arrow_speed + self.args.lead
        point = [p + v * flight for p, v in zip(enemy.position, self.velocity)]
        point[1] += self.args.drop * distance * distance + self.lift_bonus + self.args.lift
        floor_lift = getattr(self.args, "down_floor", None)
        if floor_lift is not None and anim.startswith("Down"):
            # Etourdi au sol : le corps est au niveau du sol de l'arene, bien sous la position relevee de
            # l'acteur, restee en l'air (essai aim6, capture avant tir : reticule au-dessus du corps, 5 manques).
            point[1] = py + floor_lift + self.args.drop * distance * distance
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
        if hold_fire:
            self.aligned = 0
        if self.aligned >= self.args.steady and (self.pending is None or now - self.pending[0] > 1.6):
            if beast_eye and not bow:
                self.cancel()
                self.aligned = 0
                if now - self.last_log > 2.0:
                    self.last_log = now
                    self.log("tir refuse : arc de lumiere non confirme dans les objets portes")
                return
            snap_anim = getattr(self.args, "snap_anim", None)
            make_snap = self.snaps < self.args.snap and (not snap_anim or anim.startswith(snap_anim))
            if make_snap and enemy.key not in WEAK_KEYS:
                self.hold_and_capture(f"tir{self.shots + 1:02d}_ecran{screen[0]:+.3f}_{screen[1]:+.3f}")
            shot_wall = time.time_ns() // 1_000
            self.pilot.pad(GUARD | FIRE, ms=300)
            if make_snap and enemy.key in WEAK_KEYS:
                # Ne pas attendre la capture alors que l'oeil peut se fermer.
                self.capture_async(f"tir{self.shots + 1:02d}_oeil{enemy.key - WEAK_KEY_BASE:02d}")
                self.snaps += 1
            self.drawn = False
            self.shots += 1
            self.bow_shots += 1
            fired = time.monotonic()   # apres une eventuelle capture
            self.pending = (fired, enemy.life, distance, f"({screen[0]:+.3f}, {screen[1]:+.3f})")
            if enemy.key in WEAK_KEYS and sample.weak_calls >= 0:
                self.pending_eye = (enemy.key - WEAK_KEY_BASE, sample.weak_calls)
                self.log(f"tir oeil : joueur {sample.player}, point {enemy.position}, horloge {shot_wall} us")
            else:
                self.pending_eye = None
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
    cli.add_argument("--port", type=int, default=47800, help="port du relais local de developpement")
    cli.add_argument("--target", help="cle hexadecimale de l'ennemi (defaut : le plus proche)")
    cli.add_argument("--weak-near", type=float, default=0.0,
                     help="viser l'ennemi le plus proche situe a moins de N m de la cible (points faibles de la "
                          "Bete du Fleau) ; la vie suivie reste celle de la cible (0 : jamais)")
    cli.add_argument("--orbit", type=float, default=0.0,
                     help="Bete : apres deux manques de suite sur un point faible, tirer depuis un angle decale de N "
                          "degres autour de lui, a mi-distance de --keep (0 : jamais)")
    cli.add_argument("--fire-within", type=float, default=25.0,
                     help="Bete : ne tirer sur un point faible qu'a moins de N m, sinon s'en approcher "
                          "(0 : sans limite)")
    cli.add_argument("--beast-flank", action="store_true",
                     help="Bete : chercher un angle exterieur et contourner le corps avant de viser")
    cli.add_argument("--face", action="store_true",
                     help="Bete, avec --orbit : partir de la face de l'oeil (rotation du corps publiee dans K), puis "
                          "alterner +N, -N, +2N... degres autour d'elle")
    weak = cli.add_mutually_exclusive_group()
    weak.add_argument("--weak-index", type=int, choices=range(18), metavar="N",
                      help="Bete : attendre et viser uniquement le point faible N (0 a 17) tant qu'il est allume")
    weak.add_argument("--weak-candidates", type=int, nargs="+", choices=range(18), metavar="N",
                      help="viser un point allume parmi ces indices, y compris si le groupe actif change")
    weak.add_argument("--weak-unlit", action="store_true",
                     help="essai : viser un point faible publie (K) meme si aucun n'est annonce allume "
                          "(jamais le corps) ; la vie de la cible dit si la touche compte")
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
    cli.add_argument("--down-floor", type=float,
                     help="pendant Down*, viser a cette hauteur au-dessus des pieds du joueur (m) au lieu de l'acteur")
    cli.add_argument("--snap-anim", help="captures seulement avant les tirs pendant une animation commencant ainsi")
    cli.add_argument("--tolerance", type=float, default=0.025, help="ecart ecran maximal pour tirer")
    cli.add_argument("--steady", type=int, default=3, help="releves alignes consecutifs avant le tir")
    cli.add_argument("--dodge-below", type=float, default=0.5, help="part de la vie sous laquelle esquiver")
    cli.add_argument("--bomb-reach", type=float, default=0.0,
                     help="bombe telecommandee : distance maximale de lancer, approche en courant au-dela (0 : non)")
    cli.add_argument("--bomb-window", type=float, default=4.0,
                     help="duree (s) apres le debut d'une animation --bomb-anims pendant laquelle lancer la bombe")
    cli.add_argument("--dodge-anims", nargs="+", default=["Attack"],
                     help="debuts de noms d'animation du boss qui declenchent l'esquive en courant")
    cli.add_argument("--heal-below", type=float, default=0.0,
                     help="part de la vie sous laquelle manger (0 : jamais ; menu laisse sur un fruit)")
    cli.add_argument("--heals", type=int, default=6, help="nombre maximal de soins")
    cli.add_argument("--eat", type=int, default=3, help="objets manges par soin")
    cli.add_argument("--heal-column", type=int, help=argparse.SUPPRESS)  # anciens scripts de reprise
    cli.add_argument("--bow-changes", type=int, default=3, help="changements d'arc maximum (arc casse ou roue)")
    cli.add_argument("--bomb-always", action="store_true",
                     help="fleches explosives des le depart, tir sans fenetre d'animation (sentinelles de Rudania)")
    cli.add_argument("--bomb-below", type=float, default=0.0,
                     help="part de la vie de la cible sous laquelle passer aux fleches explosives (0 : jamais)")
    cli.add_argument("--bomb-anims", nargs="*", default=["BigFireBall"],
                     help="animations de la cible pendant lesquelles tirer une fleche explosive")
    cli.add_argument("--bomb-mode", choices=("arrow", "remote"), default="arrow",
                     help="seconde phase : fleches explosives, ou bombe telecommandee (rune choisie a la roue)")
    cli.add_argument("--fire-anims", nargs="*",
                     default=["Attack_Cross", "Attack_Straight", "SmallDamage", "Damage", "Turn", "Wait_Battle"],
                     help="seconde phase a la bombe : animations (en plus de Down*) pendant lesquelles tirer a l'arc")
    cli.add_argument("--bomb-detonate", type=float, nargs="+", default=[1.5],
                     help="delais entre lancer et explosion, essayes tour a tour (s)")
    cli.add_argument("--swap-after", type=int, default=0,
                     help="tirs apres lesquels changer d'arc a la roue, avant la casse (0 : jamais)")
    cli.add_argument("--melee", action="store_true",
                     help="corps a corps verrouille (ZL) : esquive ou parade sur les attaques, puis Y")
    cli.add_argument("--melee-anims", nargs="+", default=["Attack"],
                     help="animations de la cible qui declenchent l'esquive ou la parade")
    cli.add_argument("--melee-every", type=float, default=0.0,
                     help="corps a corps : sans animation annoncee pour la cible, reagir toutes les N s (0 : jamais)")
    cli.add_argument("--dodge-kinds", nargs="+", choices=("side", "back", "parry", "strike"), default=["side", "back", "parry"],
                     help="reactions essayees tour a tour")
    cli.add_argument("--dodge-delays", type=float, nargs="+", default=[0.2, 0.5, 0.8],
                     help="delais apres l'annonce de l'attaque (s), essayes tour a tour")
    cli.add_argument("--dodge-range", type=float, default=14.0, help="distance maximale pour reagir a une attaque (m)")
    cli.add_argument("--flurry", type=float, default=2.5, help="duree des appuis sur Y apres la reaction (s)")
    cli.add_argument("--parry-anims", nargs="*", default=[],
                     help="animations du boss (champ S) pendant lesquelles parer : ZL tenu et A repete "
                          "(Ganon : Attack_Eye_Start Attack_Eye_Start_Up Attack_Eye_Loop Attack_Eye_Loop_Up)")
    cli.add_argument("--parry-window", type=float, default=6.0, help="duree maximale de la parade apres l'annonce (s)")
    cli.add_argument("--parry-snaps", type=int, default=0, help="captures pendant les N premieres parades")
    cli.add_argument("--parry-delays", type=float, nargs="*", default=[],
                     help="un seul appui sur A par laser, a ces delais apres l'annonce (balayes d'un laser a l'autre)")
    cli.add_argument("--parry-frames", type=int, nargs="*", default=[],
                     help="A ajoute par le module a ces images apres le debut de la sequence du boss (balayees "
                          "d'un laser a l'autre ; module de developpement avec COOP_TEST_RUTA)")
    cli.add_argument("--parry-lead", type=int, nargs="*", default=[],
                     help="A a ces nombres d'images avant l'impact prevu d'apres la distance (balayes d'un laser a "
                          "l'autre ; remplace --parry-frames)")
    cli.add_argument("--parry-end-snaps", type=int, default=0,
                     help="capture au debut d'Attack_Eye_End pendant les N premieres parades")
    cli.add_argument("--parry-arm", type=int, default=100,
                     help="images de la sequence d'annonce avant d'envoyer le bit 40 (Attack_Eye_Start : 112 images)")
    args = cli.parse_args()
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    pids = state.get("pids", [])
    pilot = Pilot("127.0.0.1", args.port, str(runs / f"{args.session}_combat{args.player}.log"),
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
                if fighter.last_life == 0 and fighter.pending_eye is None:
                    fighter.log("vie de la cible a 0")
                    break
    finally:
        fighter.cancel()
        fighter.log(f"{count} releves, {fighter.shots} tirs, {fighter.hits} touches")
        pilot.sock.close()


if __name__ == "__main__":
    main()
