"""Roue rapide (runes, armes, arcs, boucliers, fleches) a la manette distante : outil de developpement.

    python tools/rune_wheel.py <session> <joueur> <croix> <pas> [--capture NOM]

<croix> : UP (runes), RIGHT (armes ; arcs si --aim), LEFT (boucliers ; fleches si --aim).
<pas> : nombre de crans au stick droit (negatif : vers la gauche). La croix est maintenue pendant
toute l'operation, puis relachee : le jeu equipe l'element sous le curseur. --capture prend une
image de la roue ouverte avant de relacher (verification). Jamais distribue (build/release l'exclut).
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

from pilot import Pilot, STICK
from ruta_aim import CAMERA_STICK, GUARD, ZR

DPAD = {"LEFT": 0x1000, "UP": 0x2000, "RIGHT": 0x4000}


def spin(pilot, dpad, steps, aim=False, capture=None, game_pid=0):
    base = DPAD[dpad] | (GUARD | ZR if aim else 0)
    end = time.monotonic() + 1.0
    while time.monotonic() < end:
        pilot.pad(base, ms=400)
        time.sleep(0.2)
    for _ in range(abs(steps)):
        pilot.pad(base | CAMERA_STICK, lx=STICK if steps > 0 else -STICK, ly=0, ms=200)
        time.sleep(0.25)
        pilot.pad(base, ms=400)
        time.sleep(0.3)
    if capture and game_pid:
        proc = subprocess.Popen([sys.executable, str(Path(__file__).with_name("capture_dd.py")), str(game_pid), capture, "960"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.monotonic() + 6
        while proc.poll() is None and time.monotonic() < end:
            pilot.pad(base, ms=400)
            time.sleep(0.2)
    pilot.pad(GUARD | ZR if aim else 0, ms=300)
    time.sleep(0.4)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("session")
    cli.add_argument("player", type=int, choices=(1, 2))
    cli.add_argument("dpad", choices=sorted(DPAD))
    cli.add_argument("steps", type=int)
    cli.add_argument("--aim", action="store_true", help="arc tendu pendant la roue (arcs, fleches)")
    cli.add_argument("--capture", help="nom de l'image (build/runs/<session>_<nom>.png)")
    args = cli.parse_args()
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    pids = state.get("pids", [])
    pid = pids[args.player - 1] if len(pids) >= args.player else 0
    pilot = Pilot("127.0.0.1", 47800, str(runs / f"{args.session}_wheel{args.player}.log"), pid)
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    out = str(runs / f"{args.session}_{args.capture}.png") if args.capture else None
    try:
        spin(pilot, args.dpad, args.steps, aim=args.aim, capture=out, game_pid=pid)
        pilot.log(f"roue {args.dpad} {args.steps:+d}{' (arc tendu)' if args.aim else ''}" + (f", image {out}" if out else ""))
    finally:
        pilot.sock.close()


if __name__ == "__main__":
    main()
