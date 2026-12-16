"""Agit sur l'objet tenu par Polaris quand une sentinelle (telemetrie RUTA) passe pres d'un point.

python tools/drone_strike.py SESSION JOUEUR CLE PX PZ --release --trigger 6
  --release : B (lache l'objet, chute libre). Methode validee sur les trois patrouilles
              avant le canon 3 de Rudania : caisse 5 a 7 m au-dessus du cercle, trigger 5 a 6.5 m.
  --push    : D-pad haut pendant --dur s.
  sinon     : stick droit (--rx, --ry) pendant --dur s (balayage).
Code retour : 0 sentinelle disparue de la telemetrie, 2 toujours presente, 3 delai depasse."""
import argparse, json, math, sys, time
from pathlib import Path
TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from pilot import Pilot, STICK  # noqa
from ruta_aim import Sample  # noqa

cli = argparse.ArgumentParser()
cli.add_argument("session"); cli.add_argument("player", type=int); cli.add_argument("key")
cli.add_argument("px", type=float); cli.add_argument("pz", type=float)
cli.add_argument("--trigger", type=float, default=2.5)
cli.add_argument("--rx", type=float, default=0.0); cli.add_argument("--ry", type=float, default=1.0)
cli.add_argument("--dur", type=float, default=0.5); cli.add_argument("--push", action="store_true"); cli.add_argument("--release", action="store_true"); cli.add_argument("--timeout", type=float, default=20)
a = cli.parse_args()
runs = TOOLS.parent / "build" / "runs"
state = json.loads((runs / f"{a.session}_drive.json").read_text(encoding="utf-8-sig"))
pids = state.get("pids", [])
p = Pilot("127.0.0.1", 47800, str(runs / f"{a.session}_strike.log"), pids[a.player - 1] if len(pids) >= a.player else 0)
p.target = int(state.get("ids", {}).get(str(a.player), a.player))
p.subscribe_ruta()
key = int(a.key, 16)
t0 = time.monotonic(); prev = None; fired = None
while time.monotonic() - t0 < a.timeout:
    for _, line in p.read_ruta(0.05):
        s = Sample.parse(line)
        if not s:
            continue
        e = next((e for e in s.enemies if e.key == key), None)
        now = time.monotonic() - t0
        if e is None:
            print(f"{now:5.2f}s {a.key} absent de la telemetrie", flush=True)
            if fired is not None and now - fired > 1.0:
                sys.exit(0)
            continue
        x, y, z = e.position
        d = math.hypot(x - a.px, z - a.pz)
        approaching = prev is not None and d < prev
        prev = d
        if fired is None and approaching and d <= a.trigger:
            if a.release:
                p.pad(buttons=0x2, ms=150)  # B : lacher l'objet tenu (chute libre)
            elif a.push:
                p.pad(buttons=0x2000, ms=int(a.dur * 1000))  # croix haut : eloigner l'objet tenu
            else:
                p.pad(buttons=1 << 44, lx=a.rx * STICK, ly=a.ry * STICK, ms=int(a.dur * 1000))
            fired = now
            print(f"{now:5.2f}s declenchement, sentinelle ({x:.1f}, {y:.1f}, {z:.1f}) a {d:.1f} m", flush=True)
        elif fired is not None and now - fired > 3.0:
            print(f"{now:5.2f}s sentinelle toujours presente ({x:.1f}, {y:.1f}, {z:.1f})", flush=True)
            sys.exit(2)
print("delai depasse"); sys.exit(3)
