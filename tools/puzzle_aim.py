"""Pilotage de développement, uniquement sur le relais local avec --ruta-telemetry.

python tools/puzzle_aim.py rrw2 1 --seconds 50
python tools/puzzle_aim.py rrw2 1 --seconds 60 --stasis --approach --reference build/runs/rrm3_j1_socle.png
python tools/puzzle_aim.py grille12a 1 --seconds 60 --stasis --top
python tools/puzzle_aim.py rrw2 1 --seconds 25 --crank

La référence est une capture locale de « A Examiner » aux mêmes dimensions et dans la même langue.
Un appui ne prouve pas l'activation. Vérifier l'événement et les deux sauvegardes.
"""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import time

from pilot import Pilot, STICK
from ruta_aim import CAMERA_STICK, Sample


TERMINAL, GATE, BALL, SOCKET = 0xe725babb, 0xf9ff8411, 0xf361a91b, 0xe890934c
HUB_Y, HUB_Z = 42.5, 6.5
GEAR, RIGHT_DOOR, LEFT_DOOR = 0xae6749a0, 0x67ff7d77, 0xb5bc8dca


def crank_angle(matrix):
    if len(matrix) == 12 and all(map(math.isfinite, matrix)) and 0.9 < math.hypot(matrix[4], matrix[0]) < 1.1:
        return math.atan2(matrix[4], matrix[0])


@dataclass
class CrankMotion:
    """Un flux de matrices peut rester vivant après le lâcher de Polaris."""
    origin: tuple = ()
    since: float = 0.

    def moving(self, target, now):
        if not self.origin or math.dist(target, self.origin) >= 0.08:
            self.origin, self.since = target, now
        return now - self.since < 1.5


def crank_target(matrix, radius, lead):
    """Viser en avance sur la poignée d'une manivelle dans le plan XY."""
    angle = crank_angle(matrix)
    if angle is None:
        return None
    phase = angle + math.radians(lead)
    return matrix[3] - radius * math.cos(phase), matrix[7] - radius * math.sin(phase), matrix[11]


def crank_step(matrices, owner, now):
    """Polarisation déjà engagée. Les volets doivent être observés ouverts ensemble."""
    def recent(key, lifetime):
        data = matrices.get(key)
        if data and data[1] == owner and 0 <= now - data[0] <= lifetime:
            return data[2]
        return ()

    pivot = recent(GEAR, 0.35)
    target = crank_target(pivot, 5.1, 62)
    if target is None:
        return None, False
    for key, sign in ((RIGHT_DOOR, 1), (LEFT_DOOR, -1)):
        angle = crank_angle(recent(key, 1.0))
        if angle is None or not 14.5 <= sign * math.degrees(angle) <= 16.0:
            return target, False
    return None, True


def turn_crank(pilot, seconds):
    from combat_aim import rate_stick
    pilot.log("Poignée de Ruta à saisir d'abord avec Polaris. Seul le stick droit est piloté.")
    pilot.track_matrices((GEAR, RIGHT_DOOR, LEFT_DOOR))
    pilot.subscribe_ruta()
    start = time.monotonic()
    visit, last = None, None
    motion = CrankMotion()
    while pilot.alive and time.monotonic() - start < seconds:
        batch = pilot.read_ruta(0.15)
        now = time.monotonic()
        if last is not None and now - last > 1:
            raise SystemExit("suivi de la poignée interrompu")
        if not batch or now - batch[-1][0] > 0.15:
            continue
        sample = Sample.parse(batch[-1][1])
        if not sample or sample.busy or (visit is not None and sample.visit != visit):
            raise SystemExit("caméra indisponible, événement ou changement de visite")
        visit = sample.visit
        matrices = pilot.matrices()
        target, done = crank_step(matrices, pilot.target, now)
        if done:
            pilot.log("ouverture des deux volets observée, relâcher avec B")
            return
        if GEAR in matrices and matrices[GEAR][1] != pilot.target:
            raise SystemExit("la poignée est sous le contrôle du partenaire")
        if target and not motion.moving(target, now):
            raise SystemExit("poignée immobile, vérifier la prise de Polaris")
        projection = sample.project(target) if target else None
        if projection:
            yaw, pitch, _ = projection
            pilot.pad(CAMERA_STICK, lx=STICK * rate_stick(yaw, 11), ly=STICK * rate_stick(pitch, 11), ms=140)
            last = now
    raise SystemExit("ouverture non confirmée, vérifier la poignée et les deux volets")


def trunk_tip(degrees):
    """Rotation X du groupe 4 autour de DungeonRotateTagRemainsWater."""
    angle = math.radians(degrees)
    if angle == 0:
        return (0, 9.7, 209.263657)
    y, z = 9.7 - 50, 209.263657 - 115
    c, s = math.cos(angle), math.sin(angle)
    return (0, 50 + y * c - z * s, 115 + y * s + z * c)


def position(sample, key):
    return next((a.position for a in sample.actors if a.key == key), None)


@dataclass(frozen=True)
class Moment:
    center: tuple
    angle: float


def moment(sample):
    pos = position(sample, TERMINAL)
    if not pos:
        return None
    y, z = pos[1] - HUB_Y, pos[2] - HUB_Z
    if abs(pos[0] - 0.5) > 0.1 or not 2.85 <= math.hypot(y, z) <= 3.15:
        return None
    return Moment(pos, math.atan2(z, y))


def gate_open(sample):
    t, gate = moment(sample), position(sample, GATE)
    return bool(t and gate and math.dist(t.center[1:], gate[1:]) > 3.5)


def predict_terminal(prev, now, seconds):
    if not prev or prev.visit != now.visit or prev.busy or now.busy:
        return None
    dt = (now.us - prev.us) / 1e6
    a, b = moment(prev), moment(now)
    if not (a and b and 0 < dt <= 0.3 and 0 <= seconds <= 0.6):
        return None
    velocity = math.remainder(b.angle - a.angle, math.tau) / dt
    if abs(velocity) > 1:
        return None
    angle = b.angle + seconds * velocity
    return b.center[0], HUB_Y + 3 * math.cos(angle), HUB_Z + 3 * math.sin(angle)


def stick(sample, delta):
    """Axes monde vers stick à partir de la vue réelle. Aucune calibration par déplacement."""
    if not sample.view:
        return None
    x, _, z = delta
    vx, vz = -sample.view[8], -sample.view[10]
    scale = math.hypot(x, z) * math.hypot(vx, vz)
    if not scale > 1e-4:
        return None
    return (vx * z - vz * x) / scale, (vx * x + vz * z) / scale


def matches_prompt(region, reference):
    """Compare séparément disque et texte lumineux. Refuse par exemple « A Quitter »."""
    import numpy as np
    if region.shape != reference.shape or region.ndim != 2:
        return False
    for zone in (slice(0, 35), slice(35, None)):
        live, expected = region[:, zone] >= 180, reference[:, zone] >= 180
        if expected.sum() < 45 or (live & expected).sum() < 0.75 * (live | expected).sum():
            return False
    return True


def prompt(image):
    import numpy as np
    # Banc Eden 1280 × 810, avec barre de menus. Refuser tout autre cadrage.
    if image.size != (1280, 810):
        raise ValueError("référence attendue sur le banc Eden 1280 × 810")
    return np.asarray(image.crop((727, 613, 847, 653)).convert("L"))


def aligned_ball(image):
    """La cible doit être verte dans le viseur de Cinétis. Une boule jaune est hors cible."""
    import numpy as np
    image = np.asarray(image)
    if image.ndim != 3 or image.shape[:2] != (810, 1280) or image.shape[2] < 3:
        return False
    r, g, b = image[346:486, 570:710, :3].astype(np.int16).transpose(2, 0, 1)
    return ((g > 220) & (g - r > 25) & (r > 95) & (b < 170)).sum() > 600


def cast_window(angle, top=False):
    """Fenêtre mesurée à la butée, en fonction du sens de rotation attendu."""
    degrees = math.degrees(angle)
    return 140 < degrees < 145 if top else -57 < degrees < -44


def stasis_target(prev, sample, top=False):
    """Boule à la butée, sens vérifié et rune en visée (sélection manuelle)."""
    target = predict_terminal(prev, sample, 0.1)
    ball, t = position(sample, BALL), moment(sample)
    if (not target or not ball or sample.cryonis[:2] != (1, 0) or not gate_open(sample)
            or not 2.8 < sample.player[0] < 4.5 or abs(sample.player[1] - 45.4) > 0.5
            or abs(sample.player[2] - HUB_Z) > 2.2):
        return None
    x, y, z = ball
    if not 3.4 < math.hypot(y - HUB_Y, z - HUB_Z) < 3.8:
        return None
    change = math.remainder(t.angle - moment(prev).angle, math.tau)
    if top:
        if change >= 0 or not 130 < math.degrees(t.angle) < 177 or z >= HUB_Z:
            return None
        # Le bord du treillis cache la moitié inférieure de la boule.
        return x, y + 0.69, z - 0.32
    if change <= 0 or not -115 < math.degrees(t.angle) < -42 or z <= HUB_Z:
        return None
    return x, y + 0.30, z + 0.16


def approach(sample, previous):
    target = predict_terminal(previous, sample, 0.2)
    if target is None or not gate_open(sample):
        return None
    x, y, z = sample.player
    if not 1.65 < x < 5.2 or abs(y - target[1]) > 0.75 or abs(z - target[2]) > 1.8:
        return None
    return stick(sample, (target[0] - x, 0, target[2] - z))


def run(pilot, seconds, walk=False, reference=None, stasis=False, top=False):
    if reference or stasis:
        from PIL import Image, ImageGrab
        from capture_dd import find_main_window
        import ctypes
        from ctypes import wintypes
        ctypes.windll.user32.SetProcessDPIAware()
        hwnd = find_main_window(pilot.game_pid)
        if not hwnd:
            raise ValueError("fenêtre de jeu absente")
        if reference:
            with Image.open(reference) as frame:
                template = prompt(frame)

        def capture():
            rect = wintypes.RECT()
            if not ctypes.windll.user32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(rect)):
                raise ValueError("fenêtre de jeu fermée")
            return ImageGrab.grab((rect.left, rect.top, rect.right, rect.bottom), all_screens=True)

    if stasis:
        from combat_aim import rate_stick
        pilot.log("Cinétis à sélectionner manuellement. Visée L active, fenêtre du joueur au premier plan.")
    pilot.subscribe_ruta()
    start = time.monotonic()
    previous, visit, next_log = None, None, 0.0
    cast = None
    while pilot.alive and time.monotonic() - start < seconds:
        batch = pilot.read_ruta(0.15)
        if not batch:
            continue
        arrived, raw = batch[-1]
        sample = Sample.parse(raw)
        if not sample or time.monotonic() - arrived > 0.15:
            continue
        if visit is not None and visit != sample.visit:
            pilot.log("changement de visite, arrêt")
            return
        visit = sample.visit
        t = moment(sample)
        if arrived >= next_log:
            angle = f"{math.degrees(t.angle):.1f}" if t else "?"
            actors = " ".join(f"{o.kind}:{o.key:x}={pilot.fmt(o.position)}" for o in sample.actors)
            pilot.log(f"{sample.us} visite={visit} Link={pilot.fmt(sample.player)} angle={angle} "
                      f"grille={int(gate_open(sample))} événement={int(sample.busy)} {actors}")
            next_log = arrived + 0.45
        if stasis and cast is None:
            target = stasis_target(previous, sample, top)
            projection = sample.project(target) if target else None
            if projection:
                yaw, pitch, screen = projection
                pilot.pad(CAMERA_STICK, lx=STICK * rate_stick(yaw, 6), ly=STICK * rate_stick(pitch, 6), ms=85)
                if cast_window(t.angle, top) and screen and max(map(abs, screen)) < 0.08:
                    frame = capture()
                    if aligned_ball(frame) and time.monotonic() - arrived < 0.25:
                        pilot.pad(buttons=1, ms=200)
                        cast = time.monotonic()
                        pilot.log(f"demande de Cinétis à {math.degrees(t.angle):.1f} degrés")
                        frame.save(Path(pilot.log_file.name).with_suffix(".stasis.png"))
            previous = sample
            continue
        if cast is not None and time.monotonic() - cast > 12:
            pilot.log("fenêtre de passage terminée, arrêt")
            return
        if walk and not sample.busy and sample.cryonis[0] == 0:
            if reference and t and math.dist(sample.player, t.center) < 2.3:
                frame = capture()
                if matches_prompt(prompt(frame), template) and time.monotonic() - arrived < 0.25:
                    pilot.pad(buttons=1, ms=180)
                    pilot.log(f"commande contextuelle A en {pilot.fmt(sample.player)}")
                    frame.save(Path(pilot.log_file.name).with_suffix(".png"))
                    return
            if cast is None or time.monotonic() - cast > 0.6:
                # rrw2 à −125°. D'abord rejoindre z ≈ 6 sur la passerelle, ensuite passer la grille.
                align = (cast is not None and t and -60 < math.degrees(t.angle) < -30
                         and gate_open(sample) and 2.8 < sample.player[0] < 4.5 and sample.player[2] > 6.15)
                axes = stick(sample, (0, 0, -1)) if align else approach(sample, previous)
                if axes:
                    speed = STICK * (0.45 if align else 0.8)
                    pilot.pad(lx=axes[0] * speed, ly=axes[1] * speed, ms=75 if align else 115)
        previous = sample
    if previous is None:
        raise SystemExit("aucun relevé, vérifier le module de développement et --ruta-telemetry")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session")
    parser.add_argument("player", type=int, choices=(1, 2))
    parser.add_argument("--seconds", type=float, default=10)
    parser.add_argument("--approach", action="store_true")
    parser.add_argument("--stasis", action="store_true", help="viser la sphère, Cinétis déjà en visée, cran −125° par défaut")
    parser.add_argument("--top", action="store_true", help="essai de maintien de la grille à −150° avec --stasis")
    parser.add_argument("--crank", action="store_true", help="suivre la poignée déjà saisie avec Polaris")
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    if args.top and (not args.stasis or args.approach or args.reference):
        parser.error("--top observe le gel à −150° avec --stasis, sans franchir la grille")
    if args.crank and (args.approach or args.reference or args.stasis):
        parser.error("--crank est indépendant du passage de la grille")
    if not 0 < args.seconds < math.inf:
        parser.error("durée strictement positive et finie attendue")
    runs = Path(__file__).resolve().parents[1] / "build/runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    log = runs / f"{args.session}_puzzle{args.player}.log"
    p = Pilot("127.0.0.1", 47800, str(log), state["pids"][args.player - 1])
    p.target = int(state.get("ids", {}).get(str(args.player), args.player))
    try:
        if args.crank:
            turn_crank(p, args.seconds)
        else:
            run(p, args.seconds, args.approach, args.reference, args.stasis, args.top)
    finally:
        p.alive = False
        p.sock.close()
        p.log_file.close()


if __name__ == "__main__":
    main()
