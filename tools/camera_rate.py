"""Mesure la vitesse de rotation de la camera, arc bande, selon le debattement du stick droit (outil de dev).

  python tools/camera_rate.py <essai> <joueur 1|2> [--levels 0.22 0.4 0.6 0.8 1.0] [--hold 0.8]

Pour chaque niveau : stick droit a droite puis a gauche pendant --hold s (GUARD|ZR|CAMERA_STICK), lacet de la
camera lu dans la telemetrie (matrice de vue) avant et apres. Ecrit rad/s par niveau. Sert a regler le gain
de tools/combat_aim.py (essai aim2 : a 0,22 la camera tournait d'environ 0,7 degre par seconde).
Seules des commandes de manette sont envoyees.
"""
import argparse
import json
import math
import time
from pathlib import Path

from pilot import Pilot, STICK
from ruta_aim import CAMERA_STICK, FIRE, GUARD, ZR, Sample


def latest(pilot, timeout=0.5):
    best = None
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        for _, line in pilot.read_ruta(0.1):
            sample = Sample.parse(line)
            if sample and sample.view and (best is None or sample.us > best.us):
                best = sample
        if best:
            return best
    return best


def yaw(sample):
    # Avant de la camera = -ligne 2 de la matrice de vue.
    return math.atan2(-sample.view[8], -sample.view[10])


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("session")
    cli.add_argument("player", type=int, choices=(1, 2))
    cli.add_argument("--levels", type=float, nargs="+", default=[0.22, 0.4, 0.6, 0.8, 1.0])
    cli.add_argument("--hold", type=float, default=0.8)
    args = cli.parse_args()
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    pilot = Pilot("127.0.0.1", 47800, str(runs / f"{args.session}_camrate{args.player}.log"))
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    pilot.subscribe_ruta()
    try:
        pilot.pad(GUARD | ZR, ms=400)
        time.sleep(0.6)
        for level in args.levels:
            for side in (1, -1):
                before = latest(pilot)
                end = time.monotonic() + args.hold
                while time.monotonic() < end:
                    pilot.pad(GUARD | ZR | CAMERA_STICK, lx=side * level * STICK, ly=0, ms=120)
                    time.sleep(0.05)
                pilot.pad(GUARD | ZR, ms=300)
                time.sleep(0.25)
                after = latest(pilot)
                if before is None or after is None:
                    pilot.log(f"stick {side * level:+.2f} : pas de telemetrie")
                    continue
                delta = math.remainder(yaw(after) - yaw(before), math.tau)
                seconds = (after.us - before.us) / 1e6
                pilot.log(f"stick {side * level:+.2f} : lacet {delta:+.3f} rad en {seconds:.2f} s "
                          f"(~{abs(delta) / args.hold:.3f} rad/s de commande)")
    finally:
        pilot.pad(GUARD | FIRE, ms=250)
        pilot.sock.close()


if __name__ == "__main__":
    main()
