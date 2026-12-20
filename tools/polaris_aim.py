"""Pilote de developpement pour une cible metallique, avec des commandes de manette.

Choisir Polaris dans la roue des runes avant l'essai. Utilise COOP_REMOTE_PAD et
COOP_TEST_RUTA. Le nom de l'acteur, la hauteur visee et la destination sont configurables.
Le surlignage du jeu autorise A. La mesure du bouton et la confirmation de prise
sont distinctes : le transport attend un changement de position de l'objet.
"""

import argparse
import ctypes
import ctypes.wintypes as wt
import json
import math
from pathlib import Path
import time

from capture_dd import find_main_window
from combat_aim import rate_stick
from pilot import Pilot, STICK
from ruta_aim import CAMERA_STICK, Sample


L, A, B, UP = 0x40, 0x1, 0x2, 0x2000
R, PLUS = 0x80, 0x400


def choose_target(sample, objects, radius, height, prior=None):
    candidates = []
    for actor in objects:
        distance = math.dist(sample.player, actor.position)
        if distance > radius:
            continue
        x, y, z = actor.position
        aim = sample.project((x, y + height, z))
        if aim is not None and aim[2] is not None:
            if actor.key == prior:
                return actor, aim
            candidates.append((actor, aim, distance))
    if not candidates:
        return None
    return min(candidates, key=lambda row: math.hypot(*row[1][2]) + .025 * row[2])[:2]


def highlighted(image):
    pixels = image.load()
    colors = (pixels[x, y] for y in range(image.height) for x in range(image.width))
    yellow = sum(r > 193 and g > 145 and b < 101 and r - b > 105 for r, g, b in colors)
    return yellow > image.width * image.height / 10


def focus_pixels(pid, center_y):
    from PIL import ImageGrab

    user32 = ctypes.windll.user32
    user32.SetProcessDPIAware()
    hwnd = find_main_window(pid)
    if not hwnd or user32.IsIconic(hwnd):
        raise RuntimeError("Fenetre de jeu introuvable ou reduite")
    rect = wt.RECT()
    flags = 0x13  # NOSIZE | NOMOVE | NOACTIVATE
    user32.SetWindowPos(hwnd, wt.HWND(-1), 0, 0, 0, 0, flags)
    try:
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        x = (rect.left + rect.right) // 2
        y = rect.top + round((rect.bottom - rect.top) * center_y)
        return ImageGrab.grab(bbox=(x - 12, y - 18, x + 12, y + 18), all_screens=True).convert("RGB")
    finally:
        user32.SetWindowPos(hwnd, wt.HWND(-2), 0, 0, 0, 0, flags)


class Polaris:
    def __init__(self, pilot, args):
        self.pilot = pilot
        self.args = args
        self.rune_at = 0.0
        self.probe_at = 0.0
        self.target = None
        self.request_at = None
        self.previous_press = 0
        self.ack_at = None
        self.grabbed = False
        self.tracked = None
        self.motion_us = 0
        self.rises = 0
        self.visit = None

    def aim(self, yaw, pitch, buttons=0):
        self.pilot.pad(CAMERA_STICK | buttons, lx=rate_stick(yaw, 3.8) * STICK,
                       ly=rate_stick(pitch, 3.8) * STICK, ms=155)

    def update(self, sample, now):
        if sample.busy or not sample.view:
            return
        if sample.visit != self.visit:
            self.visit = sample.visit
            self.target = self.request_at = None
        heal_below = getattr(self.args, "heal_below", 0)
        if (heal_below and self.request_at is None and len(sample.frames) == 6
                and 0 < sample.frames[4] <= heal_below and now >= getattr(self, "heal_at", 0.0)):
            self.heal(sample.frames[4])
            return
        if self.request_at is not None:
            self.follow_grab(sample, now)
            return
        objects = [actor for actor in sample.metals if actor.name == self.args.actor]
        if now >= getattr(self, "trace_at", 0.0):
            self.trace_at = now + 2.0
            self.pilot.log(f"etat : rune {sample.cryonis}, objets {[(f'{a.key:x}', a.position) for a in objects]}, "
                           f"joueur {sample.player}")
        if not objects:
            self.target = None
            return
        if sample.cryonis[0] == 0:
            if now >= self.rune_at:
                self.pilot.pad(L, ms=230)
                self.rune_at = now + 1.0
            return
        if sample.cryonis[0] != 1:
            return
        target = choose_target(sample, objects, self.args.range, self.args.height, self.target.key if self.target else None)
        if target is None:
            self.pilot.pad(CAMERA_STICK, lx=STICK * .6, ms=155)
            return
        self.target, (yaw, pitch, screen) = target
        if now >= getattr(self, "aim_trace_at", 0.0):
            self.aim_trace_at = now + 1.0
            self.pilot.log(f"visee {self.target.key:x} ecran ({screen[0]:+.3f}, {screen[1]:+.3f})")
        # La projection vise un point dans le corps, alors que le jeu accepte
        # toute sa surface visible. Le surlignage décide dans cette zone large.
        blind = getattr(self.args, "blind", 0.0)
        near = (abs(screen[0]) < blind and abs(screen[1]) < blind) if blind else (abs(screen[0]) < .18 and abs(screen[1]) < .22)
        if near and now >= self.probe_at:
            self.probe_at = now + .10
            # --blind : cible mobile (boule de Kohga) ; la projection seule decide, sans lire le surlignage.
            if blind or highlighted(focus_pixels(self.pilot.game_pid, self.args.center_y)):
                self.pilot.pad(A, ms=450)
                self.request_at = now
                self.ack_at = None
                self.grabbed = False
                self.tracked = self.target.position
                self.motion_us = sample.us
                self.rises = 0
                self.previous_press = sample.press[0] if sample.press else 0
                self.pilot.log(f"A demande sur {self.target.name} {self.target.key:x} {self.target.position}, ecran {screen}")
                return
        self.aim(yaw, pitch)

    def heal(self, life):
        """Meme geste que combat_aim.heal : menu (dernier curseur laisse sur un Durian), A, A, puis B, B."""
        self.pilot.log(f"soin : vie {life} quarts")
        steps = ((B, .8), (PLUS, 1.6), (L, .9), (L, .9), (R, 1.5), (A, .8), (A, 3.2), (B, .9), (B, .9))
        for button, pause in steps:
            self.pilot.pad(button, ms=150)
            time.sleep(pause)
        self.heal_at = time.monotonic() + 4.0
        self.rune_at = 0.0

    def follow_grab(self, sample, now):
        age = now - self.request_at
        if sample.press and sample.press[0] != self.previous_press and self.ack_at is None:
            self.ack_at = now
            self.pilot.log(f"A observe dans le module, sequence {sample.press[0]}")
        if age < .57:
            return  # laisser l'appui et son relachement parvenir au jeu
        if age > self.args.attempt:
            self.pilot.log("Transport termine" if self.grabbed else "Prise non confirmee")
            self.pilot.pad(B, ms=180)
            self.target = self.request_at = None
            self.rune_at = now + .8
            return
        if self.ack_at is None:
            return
        actor = next((actor for actor in sample.metals if actor.key == self.target.key), None)
        if actor is None:
            return  # un autre pilier peut tomber ou monter au même endroit
        if sample.us > self.motion_us:
            self.motion_us = sample.us
            dy = actor.position[1] - self.tracked[1]
            if self.grabbed or abs(dy) > .2:
                self.tracked = actor.position
                self.rises = self.rises + 1 if dy > 0 else 0
        if not self.grabbed:
            self.grabbed = self.rises >= 2 and self.tracked[1] > self.target.position[1] + 1.0
            if self.grabbed:
                self.pilot.log("Objet leve d'apres les positions relevees")
                if self.args.destination is None and getattr(self.args, "toward", None) is None:
                    return
            else:
                self.pilot.pad(CAMERA_STICK, ly=.7 * STICK, ms=155)
                return
        if getattr(self.args, "toward", None) is not None:
            # Destination mobile : un ennemi de la telemetrie (ex. Kohga pour sa boule a pointes).
            enemy = next((e for e in sample.enemies if e.key == self.args.toward), None)
            if enemy is not None:
                x, y, z = enemy.position
                self.args.destination = (x, y + self.args.toward_lift, z)
        if self.args.destination is not None:
            aim = sample.project(self.args.destination)
            if aim is not None:
                x, _, z = sample.player
                want = math.hypot(self.args.destination[0] - x, self.args.destination[2] - z)
                held = math.hypot(self.tracked[0] - x, self.tracked[2] - z)
                self.aim(aim[0], aim[1], UP if held + .75 < want else 0)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("session")
    cli.add_argument("player", type=int, choices=(1, 2))
    cli.add_argument("--actor", required=True)
    cli.add_argument("--destination", nargs=3, type=float, metavar=("X", "Y", "Z"))
    cli.add_argument("--heal-below", type=int, default=0,
                     help="vie (quarts) sous laquelle manger l'objet sous le curseur du menu (0 : jamais)")
    cli.add_argument("--blind",type=float, default=0.0,
                     help="ecart d'ecran (0..1) sous lequel A part sans controle du surlignage (cible mobile)")
    cli.add_argument("--toward",type=lambda v: int(v, 16), help="cle d'ennemi (hex) servant de destination mobile")
    cli.add_argument("--toward-lift", type=float, default=0.0, help="hauteur visee au-dessus de cet ennemi (m)")
    cli.add_argument("--height", type=float, default=.7, help="hauteur au-dessus de l'acteur (m)")
    cli.add_argument("--range", type=float, default=13, help="portee du pilote (m)")
    cli.add_argument("--center-y", type=float, default=.525, help="position verticale du reticule dans la fenetre")
    cli.add_argument("--duration", type=float, default=120, help="duree de l'essai (s)")
    cli.add_argument("--attempt", type=float, default=7, help="delai maximum de prise et de transport (s)")
    args = cli.parse_args()
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    pilot = Pilot("127.0.0.1", 47800, str(runs / f"{args.session}_polaris{args.player}.log"), state["pids"][args.player - 1])
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    controller = Polaris(pilot, args)
    pilot.subscribe_ruta()
    try:
        end = time.monotonic() + args.duration
        while pilot.alive and time.monotonic() < end:
            frames = [s for _, row in pilot.read_ruta(.1) if (s := Sample.parse(row))]
            if frames:
                controller.update(frames[-1], time.monotonic())
    finally:
        pilot.pad(0, ms=150)
        pilot.sock.close()


if __name__ == "__main__":
    main()
