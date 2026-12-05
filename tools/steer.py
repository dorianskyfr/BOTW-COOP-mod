"""Guidage au stick gauche vers un point (x, z), pour une monture rapide (Sidon, cheval) : a chaque
releve de position, braquage proportionnel a l'angle entre le cap de Link et la cible. Entrees de
manette uniquement (message PAD), comme tools/drive.py.

Usage : python tools/steer.py <nom> <joueur> <x> <z> [tolerance_m] [duree_s] [sens]
  sens : 1 (defaut) ou -1 si le braquage part du mauvais cote.
"""
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pilot import Pilot, STICK  # noqa: E402


def main():
    name, player = sys.argv[1], int(sys.argv[2])
    tx, tz = float(sys.argv[3]), float(sys.argv[4])
    tol = float(sys.argv[5]) if len(sys.argv) > 5 else 8.0
    duration = float(sys.argv[6]) if len(sys.argv) > 6 else 60.0
    sign = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
    runs = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "runs")
    state = json.load(open(os.path.join(runs, f"{name}_drive.json")))
    p = Pilot("127.0.0.1", 47800, os.path.join(runs, f"{name}_steer.log"), state["pids"][player - 1])
    p.target = int(state.get("ids", {}).get(str(player), player))
    t_end = time.time() + duration
    last = None
    while time.time() < t_end and p.alive:
        pos = p.where()
        with p.lock:
            fwd = p.fwd
        if pos is None or fwd is None:
            time.sleep(0.1)
            continue
        dx, dz = tx - pos[0], tz - pos[2]
        dist = math.hypot(dx, dz)
        if dist < tol:
            p.log(f"cap : arrive a {dist:.1f} m, position {p.fmt()}")
            break
        # Cap en mouvement si disponible (plus fiable que l'orientation du modele).
        hx, hz = fwd
        if last is not None:
            mx, mz = pos[0] - last[0], pos[2] - last[2]
            if math.hypot(mx, mz) > 0.3:
                hx, hz = mx, mz
        last = pos
        ang = math.atan2(hx * dz - hz * dx, hx * dx + hz * dz)  # >0 : cible a gauche (repere x, z)
        lx = max(-1.0, min(1.0, -sign * ang * 1.5))
        ly = 1.0 if abs(ang) < 1.2 else 0.4
        p.pad(lx=lx * STICK, ly=ly * STICK, ms=350)
        if int(time.time() * 2) % 4 == 0:
            p.log(f"cap : distance {dist:.0f} m, angle {math.degrees(ang):.0f} deg, stick ({lx:.2f}, {ly:.2f})")
        time.sleep(0.3)
    p.pad(ms=100)
    p.log(f"cap : fin, position {p.fmt()}")


if __name__ == "__main__":
    main()
