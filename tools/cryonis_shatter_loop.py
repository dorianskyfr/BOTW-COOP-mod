"""Essai de regression Cryonis (casse demandee par des partenaires) : J1 reel cree des piliers, les faux joueurs
(tools/fake_partners.py --shatter 3) demandent tous leur casse en meme temps, on compte les lectures Unmapped.

Prerequis : session run-live <nom> avec J1 sur le pont de Ruta (goto 23 3, goto 8 3, profil t_mp4_1), Cryonis choisi,
fake_partners.py --count 2 --shatter 3 lance. Usage : python tools/cryonis_shatter_loop.py <nom> <cycles>
Visee : face (-11.1, 17.4), L, camera (-0.6, -0.35, 0.7) ; invite « Freeze » reconnue au bouton A blanc (735, 595).
"""
import subprocess, sys
from PIL import Image
name, cycles = sys.argv[1], int(sys.argv[2])
root = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))


def drive(*cmd):
    args = []
    for part in cmd:
        args += part.split() + [","]
    subprocess.run([sys.executable, r"tools\drive.py", name, "to", "1", ","] + args[:-1], cwd=root, capture_output=True, text=True)


def prompt(label):
    drive(f"shot {label}")
    im = Image.open(fr"{root}\build\runs\{name}_{label}.png").convert("RGB")
    return sum(1 for x in range(722, 750) for y in range(582, 608) if min(im.getpixel((x, y))) > 225) > 120


def lines():
    with open(fr"{root}\build\runs\{name}_game.txt", encoding="utf-8", errors="replace") as f:
        return [l.rstrip() for l in f if "glace :" in l or "Unmapped" in l]


done = 0
for c in range(cycles):
    before = len(lines())
    if prompt(f"m{c}_pre"):
        drive("press B", "wait 1")
    drive("face -11.1 17.4", "press L", "wait 2.5", "camera -0.6 -0.35 0.7", "wait 0.8")
    if not prompt(f"m{c}"):
        drive("camera 0 0.3 0.2", "wait 0.8")
        if not prompt(f"m{c}b"):
            print(f"cycle {c}: pas d'invite", flush=True)
            drive("press B", "wait 1")
            continue
    drive("press A", "wait 9")
    new = lines()[before:]
    done += 1
    print(f"cycle {c}: " + " | ".join(l.split("] ")[-1] for l in new), flush=True)
all_lines = lines()
print("piliers casses :", sum("a disparu" in l for l in all_lines), "| Unmapped total :", sum("Unmapped" in l for l in all_lines))

