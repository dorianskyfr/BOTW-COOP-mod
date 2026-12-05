"""Visee a l'arc avec les vraies commandes du jeu (essai a deux instances, tools/run-live.ps1).

Boucle : capture rapide de la fenetre du joueur, recherche de la plus grande tache de la couleur
cherchee (orbes roses de Vah Ruta par defaut), stick droit pour amener la tache au centre du
reticule, ZR maintenu pendant la visee puis relache pour tirer. Aucune ecriture dans le jeu :
seules des entrees de manette passent par le relais (message PAD), comme tools/drive.py.

Usage : python tools/aim.py <nom> <joueur> [duree_s] [couleur] [tirs] [taille_min]
  couleur : pink (orbes, defaut) | ice (blocs de glace, blanc-bleu)
Journal : build/runs/<nom>_aim.log ; captures de chaque tir : build/runs/<nom>_aim_<n>.png
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import sys
import time

import numpy as np
from PIL import ImageGrab

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pilot import Pilot, STICK  # noqa: E402
from capture_dd import find_main_window  # noqa: E402

ZR = 0x200
RIGHT_STICK = 1 << 44


def mask_for(img, color):
    a = np.asarray(img, dtype=np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if color == "ice":
        return (r > 200) & (g > 215) & (b > 225) & (abs(r - b) < 45)
    # Rose lumineux des orbes : rouge et bleu forts, vert faible.
    return (r > 200) & (b > 90) & (g < 130) & (r - g > 110)


def biggest_blob(mask, cell=8, min_cells=2):
    """Grille grossiere : cellules riches en pixels, regroupees par voisinage ; renvoie (cx, cy, taille)."""
    h, w = mask.shape
    gh, gw = h // cell, w // cell
    grid = mask[:gh * cell, :gw * cell].reshape(gh, cell, gw, cell).sum(axis=(1, 3)) >= cell * cell // 4
    seen = np.zeros_like(grid, dtype=bool)
    best = None
    for y in range(gh):
        for x in range(gw):
            if not grid[y, x] or seen[y, x]:
                continue
            stack, cells = [(y, x)], []
            seen[y, x] = True
            while stack:
                cy, cx = stack.pop()
                cells.append((cy, cx))
                for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                    if 0 <= ny < gh and 0 <= nx < gw and grid[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(cells) >= min_cells and (best is None or len(cells) > best[2]):
                ys = [c[0] for c in cells]
                xs = [c[1] for c in cells]
                best = ((sum(xs) / len(xs) + 0.5) * cell, (sum(ys) / len(ys) + 0.5) * cell, len(cells))
    return best


def main():
    name, player = sys.argv[1], int(sys.argv[2])
    duration = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
    color = sys.argv[4] if len(sys.argv) > 4 else "pink"
    max_shots = int(sys.argv[5]) if len(sys.argv) > 5 else 99
    # Taille minimale de la tache (cellules de 8 px) pour viser : un orbe lointain vu depuis l'eau
    # mesure ~12 cellules ; on attend d'en etre pres (saut de la cascade) pour ne pas gaspiller de fleches.
    min_size = int(sys.argv[6]) if len(sys.argv) > 6 else 25
    runs = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "runs")
    state = json.load(open(os.path.join(runs, f"{name}_drive.json")))
    pid = state["pids"][player - 1]
    p = Pilot("127.0.0.1", 47800, os.path.join(runs, f"{name}_aim.log"), pid)
    p.target = int(state.get("ids", {}).get(str(player), player))

    ctypes.windll.user32.SetProcessDPIAware()
    hwnd = find_main_window(pid)
    user32 = ctypes.windll.user32
    user32.SetWindowPos(wt.HWND(hwnd), wt.HWND(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
    rect = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    W, H = rect.right - rect.left, rect.bottom - rect.top
    # Zone de jeu : sous la barre de titre et le menu d'Eden, au-dessus de sa barre d'etat (mesure sur captures).
    top, bottom = int(H * 0.115), int(H * 0.915)
    cx0, cy0 = W / 2.0, (top + bottom) / 2.0
    p.log(f"visee : fenetre {W}x{H}, centre du reticule ({cx0:.0f}, {cy0:.0f}), couleur {color}")

    t_end = time.time() + duration
    aiming = False
    locked = 0
    shots = 0
    frames = 0
    while time.time() < t_end and shots < max_shots and p.alive:
        img = ImageGrab.grab(bbox=(rect.left, rect.top + top, rect.right, rect.top + bottom), all_screens=True)
        frames += 1
        blob = biggest_blob(mask_for(img, color))
        if blob is not None and blob[2] < min_size:
            blob = None
        if blob is None:
            if aiming:
                p.pad(buttons=ZR, ms=250)  # garde l'arc tendu un instant
            locked = 0
            time.sleep(0.05)
            continue
        bx, by = blob[0], blob[1] + top
        ex, ey = bx - cx0, by - cy0
        if not aiming:
            aiming = True
            p.log(f"visee : cible ({bx:.0f}, {by:.0f}) taille {blob[2]}, ecart ({ex:.0f}, {ey:.0f}) -> ZR")
        if abs(ex) < 14 and abs(ey) < 14:
            locked += 1
            p.pad(buttons=ZR, ms=200)
            if locked >= 2:
                p.pad(buttons=0, ms=120)  # relache : tir
                shots += 1
                p.log(f"visee : tir n.{shots}, ecart ({ex:.0f}, {ey:.0f}), images {frames}")
                img.save(os.path.join(runs, f"{name}_aim_{shots}.png"))
                aiming = False
                locked = 0
                time.sleep(1.2)
            continue
        locked = 0
        # Commande proportionnelle bornee ; 260 px d'ecart = stick a fond.
        rx = max(-1.0, min(1.0, ex / 260.0))
        ry = max(-1.0, min(1.0, -ey / 260.0))
        if abs(rx) < 0.12 and ex != 0:
            rx = 0.12 if ex > 0 else -0.12
        if abs(ry) < 0.12 and ey != 0:
            ry = 0.12 if ey < 0 else -0.12
        p.pad(buttons=ZR | RIGHT_STICK, lx=rx * STICK, ly=ry * STICK, ms=120)
        time.sleep(0.09)
    if aiming:
        p.pad(buttons=0, ms=100)
    p.log(f"visee : fin, {shots} tir(s), {frames} images")


if __name__ == "__main__":
    main()
