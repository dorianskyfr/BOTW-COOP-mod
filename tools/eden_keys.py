"""Touche locale de la fenetre Eden, sans passer par le relais (banc de test uniquement).

Exemple : python tools/eden_keys.py <essai> <joueur> turbo   (Ctrl+Z : bascule du mode Turbo d'Eden,
raccourci « Toggle Turbo Speed » de qt-config.ini). La fenetre passe au premier plan le temps de l'appui.
          python tools/eden_keys.py <essai> <joueur> A [--at EPOCH] [--ms 250]
Les boutons utilisent le clavier configure du profil portable, et non le numero reseau.
"""
import argparse
import ctypes
import ctypes.wintypes as wt
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from capture_dd import find_main_window  # noqa: E402

VK = {"ctrl": 0x11, "z": 0x5A}
COMBOS = {"turbo": ("ctrl", "z")}


def target_pid(pids, player):
    if not 1 <= player <= len(pids):
        raise ValueError("indice d'instance absent")
    return int(pids[player - 1])


def test_config(root, exe):
    test = (root / "build/eden").resolve()
    exe = exe.resolve()
    if exe.parent.parent != test or not exe.parent.name.startswith("t_") or exe.name.lower() != "eden.exe":
        raise ValueError("fenetre hors du banc Eden")
    return exe.parent / "user/config/qt-config.ini"


def binding(lines, button):
    prefix = f"player_0_button_{button.lower()}="
    for line in lines:
        if not line.startswith(prefix):
            continue
        fields = dict(part.split(":", 1) for part in line[len(prefix):].strip('"').split(",") if ":" in part)
        if fields.get("engine") == "keyboard" and fields.get("toggle", "0") == "0":
            code = int(fields.get("code", "0"))
            if 65 <= code <= 90:
                return code
    raise ValueError(f"{button} exige une touche clavier A-Z sans bascule")


def executable(pid):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = wt.HANDLE
    handle = kernel.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        path, size = ctypes.create_unicode_buffer(32768), wt.DWORD(32768)
        if not kernel.QueryFullProcessImageNameW(wt.HANDLE(handle), 0, path, ctypes.byref(size)):
            raise ctypes.WinError(ctypes.get_last_error())
        return Path(path.value)
    finally:
        kernel.CloseHandle(wt.HANDLE(handle))


def post_button(pid, hwnd, code, ms):
    """Messages Qt cibles, sans simuler une frappe globale sur le bureau."""
    user32 = ctypes.windll.user32
    owner = wt.DWORD()
    user32.GetWindowThreadProcessId(wt.HWND(hwnd), ctypes.byref(owner))
    if owner.value != pid:
        raise ValueError("fenetre fermee ou remplacee")
    flags = 1 | (user32.MapVirtualKeyW(code, 0) << 16)
    if not user32.PostMessageW(wt.HWND(hwnd), 0x100, code, flags):
        raise ctypes.WinError()
    try:
        time.sleep(ms / 1000)
    finally:
        if not user32.PostMessageW(wt.HWND(hwnd), 0x101, code, flags | 0xC0000000):
            raise ctypes.WinError()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("player", type=int)
    parser.add_argument("button")
    parser.add_argument("--at", type=float)
    parser.add_argument("--ms", type=int, default=250)
    args = parser.parse_args()
    if not 30 <= args.ms <= 2000:
        parser.error("duree attendue de 30 a 2000 ms")
    root = Path(__file__).resolve().parents[1]
    state = root / "build/runs" / f"{args.name}_drive.json"
    player, combo = args.player, args.button
    pid = target_pid(json.loads(state.read_text(encoding="utf-8-sig"))["pids"], player)
    if combo not in COMBOS:
        config = test_config(root, executable(pid))
        code = binding(config.read_text(encoding="utf-8").splitlines(), combo)
    if args.at is not None:
        delay = args.at - time.time()
        if not -0.1 <= delay <= 300:
            parser.error("instant depasse ou trop lointain")
        time.sleep(max(0, delay))
    user32 = ctypes.windll.user32
    hwnd = find_main_window(pid)
    if not hwnd:
        raise SystemExit("pas de fenetre")
    if combo not in COMBOS:
        start = time.time_ns()
        post_button(pid, hwnd, code, args.ms)
        print(f"{start}..{time.time_ns()} ns : {combo} transmis a Eden {player} PID {pid} (sans relais)")
        return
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
