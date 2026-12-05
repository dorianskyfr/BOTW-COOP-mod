"""Raccourci clavier envoye a la fenetre d'une instance Eden (outil d'essai, poste local uniquement).

Exemple : python tools/eden_keys.py <essai> <joueur> turbo   (Ctrl+Z : bascule du mode Turbo d'Eden,
raccourci « Toggle Turbo Speed » de qt-config.ini). La fenetre passe au premier plan le temps de l'appui.
"""
import ctypes
import ctypes.wintypes as wt
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capture_dd import find_main_window  # noqa: E402

VK = {"ctrl": 0x11, "z": 0x5A}
COMBOS = {"turbo": ("ctrl", "z")}


def main():
    name, player, combo = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    runs = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "runs")
    pid = json.load(open(os.path.join(runs, f"{name}_drive.json")))["pids"][player - 1]
    user32 = ctypes.windll.user32
    hwnd = find_main_window(pid)
    if not hwnd:
        raise SystemExit("pas de fenetre")
    user32.ShowWindow(wt.HWND(hwnd), 9)
    user32.SetForegroundWindow(wt.HWND(hwnd))
    time.sleep(0.3)
    keys = [VK[k] for k in COMBOS[combo]]
    for k in keys:
        user32.keybd_event(k, 0, 0, 0)
        time.sleep(0.05)
    for k in reversed(keys):
        user32.keybd_event(k, 0, 2, 0)
        time.sleep(0.05)
    print(f"{combo} envoye a la fenetre de J{player} (PID {pid})")


if __name__ == "__main__":
    main()
