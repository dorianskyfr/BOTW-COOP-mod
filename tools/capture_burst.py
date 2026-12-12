"""capture_burst.py session joueur secondes prefixe [periode] : captures en rafale horodatees (temps mural).

Capture directe de l'ecran sur le rectangle de la fenetre du jeu (fenetre visible et devant)."""
import ctypes, ctypes.wintypes as W, json, sys, time
from pathlib import Path
from PIL import ImageGrab

repo = Path(__file__).resolve().parent.parent  # depot ou worktree de ce script
runs = repo / "build" / "runs"
session, player, dur, prefix = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
period = float(sys.argv[5]) if len(sys.argv) > 5 else 0.4
state = json.loads((runs / f"{session}_drive.json").read_text(encoding="utf-8-sig"))
pid = state["pids"][player - 1]
u = ctypes.windll.user32
u.SetProcessDPIAware()
found = []


@ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
def cb(h, _):
    p = W.DWORD()
    u.GetWindowThreadProcessId(h, ctypes.byref(p))
    if p.value == pid and u.IsWindowVisible(h):
        r = W.RECT()
        u.GetWindowRect(h, ctypes.byref(r))
        if r.right - r.left > 300:
            found.append((h, (r.left, r.top, r.right, r.bottom)))
    return True


u.EnumWindows(cb, 0)
h, box = found[0]
u.SetForegroundWindow(h)
time.sleep(0.3)
out = runs / f"{session}_{prefix}"
out.mkdir(exist_ok=True)
t0 = time.time()
k = 0
with open(out / "temps.txt", "w") as f:
    while time.time() - t0 < dur:
        t = time.time() - t0
        im = ImageGrab.grab(bbox=box, all_screens=True)
        im = im.resize((im.width // 2, im.height // 2))
        im.save(out / f"{k:03d}.png")
        f.write(f"{k} {t:.2f}\n")
        f.flush()
        k += 1
        time.sleep(max(0.0, period - (time.time() - t0 - t)))
print(k, "captures", out, box)

