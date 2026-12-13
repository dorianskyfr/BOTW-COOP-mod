"""Escorte de Yunobo sous le premier drone de Rudania (outil de developpement, jamais distribue).

Build : -DCOOP_REMOTE_PAD -DCOOP_TEST_RUTA, relais avec --ruta-telemetry. Le module publie les sentinelles
RemainsFire_Drone_* parmi les ennemis du releve (cle = HashId de la carte).

  python tools/escort_yunobo.py <essai> <joueur> [--drone de7bb1ac] [--hide X Z] [--go X Z ...]

Deroule (premier drone, rail de A a B, ~19 s aller-retour, ~3,5 s d'arret a chaque bout) :
1. attendre au point de depart que le drone s'eloigne vers B (abscisse le long du rail > --leave) ;
2. courir jusqu'a l'abri sous le rocher (--hide), Yunobo suit ; puis sifflet (BAS) : Yunobo s'arrete ;
3. attendre que le drone revienne, passe au-dessus et atteigne A (abscisse < --back) ;
4. sifflet (Yunobo repart) et course par les points --go, loin du bout B.
Seules des commandes de manette sont envoyees.
"""

import argparse
import json
import math
from pathlib import Path
import sys
import time

from combat_aim import move_stick
from pilot import Pilot, STICK
from ruta_aim import Sample

DOWN = 0x8000
A = (2336.5, -2347.5)
B = (2369.9, -2317.4)


def along(point, a=A, b=B):
    """Abscisse (m) d'un point (x, z) le long du rail A -> B (A et B reglables par --rail)."""
    lx, lz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(lx, lz)
    return ((point[0] - a[0]) * lx + (point[1] - a[1]) * lz) / n


def departing(previous, current, args):
    return (previous is not None and current is not None and
            args.leave < current < args.leave_max and current - previous > 0.02)


def parse_args(argv=None):
    cli = argparse.ArgumentParser()
    cli.add_argument("session")
    cli.add_argument("player", type=int)
    cli.add_argument("--port", type=int, default=47800)
    cli.add_argument("--drone", default="de7bb1ac")
    cli.add_argument("--hide", type=float, nargs=2, default=(2353.6, -2332.1))
    cli.add_argument("--go", type=float, nargs="+")
    cli.add_argument("--walk-only", action="store_true",
                     help="suivre les points --go directement, sans attente ni sifflet")
    cli.add_argument("--leave", type=float, default=1.0, help="partir quand le drone depasse cette abscisse en s'eloignant")
    cli.add_argument("--leave-max", type=float, default=12.0, help="... et tant qu'il est encore sous cette abscisse")
    cli.add_argument("--back", type=float, default=3.0, help="repartir quand le drone revient sous cette abscisse")
    cli.add_argument("--settle", type=float, default=2.5, help="s a l'abri avant le sifflet d'arret")
    cli.add_argument("--duration", type=float, default=120.0)
    cli.add_argument("--dry", action="store_true", help="journaliser sans bouger")
    cli.add_argument("--rail", type=float, nargs=4, metavar=("AX", "AZ", "BX", "BZ"),
                     help="extremites du rail du drone (defaut : premier drone)")
    args = cli.parse_args(argv)
    args.a, args.b = (tuple(args.rail[:2]), tuple(args.rail[2:])) if args.rail else (A, B)
    length = math.dist(args.a, args.b)
    if not math.isfinite(length) or length == 0:
        cli.error("rail sans longueur finie positive")
    if not (0 <= args.leave < min(args.leave_max, length) and math.isfinite(args.leave_max)):
        cli.error("fenetre de depart inaccessible sur ce rail")
    if args.go is None:
        if args.walk_only:
            cli.error("--walk-only exige des points --go explicites")
        # rdn7 J2 : filer vers (2385, -2312) fait grimper Link sur la paroi.
        # Longer le virage du sentier pour que Yunobo sorte aussi du faisceau.
        args.go = [2366.0, -2320.5, 2373.0, -2316.7, 2380.0, -2305.0,
                   2390.5, -2288.1, 2405.0, -2287.0]
    if not all(map(math.isfinite, args.go + list(args.hide))):
        cli.error("coordonnees non finies")
    if len(args.go) % 2:
        cli.error("--go attend des couples X Z")
    return args


def main():
    args = parse_args()
    runs = Path(__file__).resolve().parents[1] / "build" / "runs"
    state = json.loads((runs / f"{args.session}_drive.json").read_text(encoding="utf-8-sig"))
    pids = state.get("pids", [])
    pilot = Pilot("127.0.0.1", args.port, str(runs / f"{args.session}_escort{args.player}.log"),
                  pids[args.player - 1] if len(pids) >= args.player else 0)
    pilot.target = int(state.get("ids", {}).get(str(args.player), args.player))
    key = int(args.drone, 16)
    route = list(zip(args.go[0::2], args.go[1::2]))
    phase = "course" if args.walk_only else "attente"
    phase_at = progress_at = time.monotonic()
    best = math.inf
    last_s, last_log, settle_at = None, 0.0, None
    last_us = -1
    log = lambda text: pilot.log(f"escorte : {text}")

    def whistle():
        if args.dry:
            return
        pilot.pad(DOWN, ms=200)
        time.sleep(0.35)
        pilot.pad(0, ms=100)

    def steer(sample, target, tol=0.8):
        dx, dz = target[0] - sample.player[0], target[1] - sample.player[2]
        if math.hypot(dx, dz) <= tol:
            if not args.dry:
                pilot.pad(0, ms=120)
            return True
        lx, ly = move_stick(sample, dx, dz)
        if not args.dry:
            pilot.pad(0, lx=lx * STICK, ly=ly * STICK, ms=250)
        return False

    try:
        pilot.subscribe_ruta()
        end = time.monotonic() + args.duration
        while time.monotonic() < end and pilot.alive and phase != "fin":
            latest = None
            for _, line in pilot.read_ruta(0.08):
                sample = Sample.parse(line)
                if sample and (latest is None or sample.us > latest.us):
                    latest = sample
            if latest is None or latest.us <= last_us:
                continue
            last_us = latest.us
            now = time.monotonic()
            drone = next((e for e in latest.enemies if e.key == key), None)
            s = along((drone.position[0], drone.position[2]), args.a, args.b) if drone else None
            moving = None if s is None or last_s is None else s - last_s
            leaving = departing(last_s, s, args)
            last_s = s
            px, py, pz = latest.player
            if now - last_log > 1.0:
                last_log = now
                flat = math.hypot(drone.position[0] - px, drone.position[2] - pz) if drone else -1
                log(f"{phase} : joueur ({px:.1f}, {py:.1f}, {pz:.1f}), drone s={s if s is None else round(s, 1)} "
                    f"a {flat:.1f} m (plan)")
            if phase == "attente":
                if not args.dry:
                    pilot.pad(0, ms=120)
                if leaving:
                    phase, phase_at = "abri", now
                    log(f"depart vers l'abri, drone a s={s:.1f} en eloignement")
            elif phase == "abri":
                if steer(latest, args.hide):
                    if settle_at is None:
                        settle_at = now
                        log(f"a l'abri apres {now - phase_at:.1f} s")
                    elif now - settle_at > args.settle:
                        whistle()
                        log("sifflet : Yunobo s'arrete")
                        phase, phase_at = "cache", now
                else:
                    settle_at = None
            elif phase == "cache":
                if not args.dry:
                    pilot.pad(0, ms=120)
                if moving is not None and s < args.back and moving <= 0:
                    whistle()
                    log(f"drone revenu a s={s:.1f} : sifflet, Yunobo repart")
                    phase, phase_at = "course", now
            elif phase == "course":
                distance = math.hypot(route[0][0] - px, route[0][1] - pz)
                if distance < best - 0.4:
                    best, progress_at = distance, now
                elif not args.dry and now - progress_at >= 4:
                    log(f"blocage a {distance:.1f} m du point {route[0]}, arret")
                    return 1
                if steer(latest, route[0], tol=1.5):
                    best = math.inf
                    log(f"point ({route[0][0]:.0f}, {route[0][1]:.0f}) atteint apres {now - phase_at:.1f} s")
                    route.pop(0)
                if not route:
                    phase = "fin"
            time.sleep(0.02)
    finally:
        if not args.dry:
            pilot.pad(0, ms=100)
        log(f"fin en phase {phase}")
        pilot.sock.close()
    if args.walk_only and not args.dry and phase != "fin":
        return 1


if __name__ == "__main__":
    sys.exit(main())
