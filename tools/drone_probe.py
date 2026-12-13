"""Sonde de telemetrie : affiche les ennemis publies (cle, position, PV) vus par un joueur.

Outil de developpement pour l'escorte de Yunobo (sentinelles de Rudania) :
    python tools/drone_probe.py SESSION JOUEUR [--seconds 2]
"""
import argparse
import json
import math
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pilot import Pilot  # noqa: E402
from ruta_aim import Sample  # noqa: E402


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("session")
    cli.add_argument("player", type=int)
    cli.add_argument("--port", type=int, default=47800)
    cli.add_argument("--seconds", type=float, default=2.0)
    cli.add_argument("--watch", help="cle hexadecimale : journalise sa position toutes les --every s")
    cli.add_argument("--every", type=float, default=0.5)
    args = cli.parse_args()
    if not all(math.isfinite(v) and v > 0 for v in (args.seconds, args.every)):
        cli.error("--seconds et --every doivent être finis et strictement positifs")
    watch = int(args.watch, 16) if args.watch else None
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    pids = state.get("pids", [])
    pilot = Pilot("127.0.0.1", args.port, str(runs / f"{args.session}_probe{args.player}.log"),
                  pids[args.player - 1] if len(pids) >= args.player else 0)
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    pilot.subscribe_ruta()
    latest = None
    start = time.monotonic()
    end = start + args.seconds
    last_printed_us = None
    next_print = start
    while time.monotonic() < end:
        for _, line in pilot.read_ruta(0.1):
            sample = Sample.parse(line)
            if sample and (latest is None or sample.us > latest.us):
                latest = sample
        now = time.monotonic()
        if watch is not None and latest is not None and latest.us != last_printed_us and now >= next_print:
            last_printed_us = latest.us
            next_print = now + args.every
            e = next((e for e in latest.enemies if e.key == watch), None)
            where = "absent" if e is None else f"({e.position[0]:.1f}, {e.position[1]:.1f}, {e.position[2]:.1f})"
            print(f"{now - start:6.1f}s {args.watch} {where}", flush=True)
    pilot.sock.close()
    if latest is None:
        print("aucun echantillon")
        return 1
    px, py, pz = latest.player
    print(f"joueur ({px:.1f}, {py:.1f}, {pz:.1f})")
    for e in latest.enemies:
        x, y, z = e.position
        print(f"  {e.key:08x} ({x:.1f}, {y:.1f}, {z:.1f}) PV {e.life}/{e.max_life}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
