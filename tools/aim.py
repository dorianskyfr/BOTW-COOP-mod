"""Visee a l'arc avec les vraies commandes du jeu (essai a deux instances, tools/run-live.ps1).

Boucle : suit les taches de la couleur cherchee sur des images distinctes et recentre au stick
droit. Le build de developpement annule la visee si la capture ou le relais s'interrompt.
Les entrees de manette passent par le relais (message PAD), comme tools/drive.py.

Usage : python tools/aim.py <nom> <joueur> [duree_s] [couleur] [tirs] [taille_min]
  couleur : pink (orbes, defaut) | ice (blocs blancs) | blue (trainees) | ruta (cascades)
            | cryonis (lancer avec Cryonis selectionne et reticule ferme)
Journal : build/runs/<nom>_aim.log ; captures de chaque tir : build/runs/<nom>_aim_<n>.png
"""
import argparse
import ctypes
import ctypes.wintypes as wt
import json
import os
import sys
import time

import numpy as np
from PIL import Image, ImageGrab

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pilot import Pilot, STICK  # noqa: E402
from capture_dd import find_main_window  # noqa: E402

ZR = 0x200
GUARD = 1 << 43
FIRE = 1 << 42
RIGHT_STICK = 1 << 44
PAD_MARKER = "visee protegee PAD active"


def mask_for(img, color):
    a = np.asarray(img, dtype=np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if color == "blue":
        # Projectiles de Vah Ruta (RemainsWaterChaseBullet) : trainees bleu sature.
        return (b > 190) & (r < 140) & (b - r > 90) & (b - g > 25)
    if color == "ice":
        return (r > 200) & (g > 215) & (b > 225) & (abs(r - b) < 45)
    # Rose lumineux des orbes : rouge et bleu forts, vert faible.
    return (r > 200) & (b > 90) & (g < 130) & (r - g > 110)


def blobs(mask, cell=8, min_cells=2):
    """Renvoie les groupes de cellules riches en pixels sous forme (cx, cy, taille)."""
    h, w = mask.shape
    gh, gw = h // cell, w // cell
    grid = mask[:gh * cell, :gw * cell].reshape(gh, cell, gw, cell).sum(axis=(1, 3)) >= cell * cell // 4
    seen = np.zeros_like(grid, dtype=bool)
    for y, x in zip(*grid.nonzero()):
        if seen[y, x]:
            continue
        stack = [(y, x)]
        seen[y, x] = True
        sum_x = sum_y = size = 0
        while stack:
            cy, cx = stack.pop()
            sum_x += cx
            sum_y += cy
            size += 1
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < gh and 0 <= nx < gw and grid[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if size >= min_cells:
            yield ((sum_x / size + 0.5) * cell, (sum_y / size + 0.5) * cell, size)


class TargetTrack:
    def __init__(self):
        self.last = None
        self.velocity = (0.0, 0.0)
        self.time = 0.0
        self.observations = 0

    def update(self, candidates, now, frame_period, center):
        elapsed = now - self.time
        if self.last is not None and elapsed > max(0.25, 3 * frame_period):
            self.last = None
            self.observations = 0
            self.velocity = (0.0, 0.0)
        if not candidates:
            return None
        if self.last is None:
            x, y = center
            target = min(candidates, key=lambda blob: (blob[0] - x)**2 + (blob[1] - y)**2)
        else:
            x = self.last[0] + self.velocity[0] * elapsed
            y = self.last[1] + self.velocity[1] * elapsed
            target = min(candidates, key=lambda blob: (blob[0] - x)**2 + (blob[1] - y)**2)
            if (target[0] - x)**2 + (target[1] - y)**2 > (abs(center[0]) * 0.36)**2:
                return None
            if elapsed > 0:
                self.velocity = ((target[0] - self.last[0]) / elapsed, (target[1] - self.last[1]) / elapsed)
        self.observations += 1
        self.last = target
        self.time = now
        lead = min(frame_period, 0.09) * 0.5
        return (target[0] + self.velocity[0] * lead, target[1] + self.velocity[1] * lead)


class WindowFrames:
    def __init__(self, bbox):
        self.bbox = bbox
        self.camera = None
        self.source = "GDI"
        self.backends = iter(())
        self.last_frame = 0.0
        try:
            import dxcam

            # L'API DXGI prend des coordonnées relatives à la sortie vidéo. Sur une seule
            # sortie principale, ce sont aussi les coordonnées du cadre de la fenêtre.
            outputs = dxcam.output_info().strip().splitlines()
            if len(outputs) == 1 and "Primary:True" in outputs[0] and min(bbox[:2]) >= 0:
                self.backends = iter(("dxgi", "winrt"))
                self.create = dxcam.create
        except (ImportError, OSError, RuntimeError, ValueError):
            pass
        self.next_backend()

    def next_backend(self):
        self.close()
        self.source = "GDI"
        for backend in self.backends:
            try:
                options = {} if backend == "dxgi" else {"backend": backend}
                self.camera = self.create(output_color="BGRA", **options)
            except (ImportError, OSError, RuntimeError, TypeError, ValueError):
                continue
            if self.bbox[2] <= self.camera.width and self.bbox[3] <= self.camera.height:
                self.source = backend
                self.last_frame = time.monotonic()
                return
            self.close()

    def grab(self):
        if self.camera is not None:
            try:
                frame = self.camera.grab(region=self.bbox)
            except (OSError, RuntimeError, ValueError):
                self.next_backend()
            else:
                if frame is not None:
                    self.last_frame = time.monotonic()
                    return Image.fromarray(frame[:, :, [2, 1, 0]])
                if time.monotonic() - self.last_frame < 0.55:
                    return None
                self.next_backend()
            if self.camera is not None:
                return None
        return ImageGrab.grab(bbox=self.bbox, all_screens=True)

    def close(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None


def run(p, capture, duration, color, max_actions, min_size, width):
    ruta = color == "ruta"
    cryonis = color == "cryonis"
    color = "pink" if ruta else "blue" if cryonis else color
    falls = [(3636.5, -171.5), (3671.3, -151.4), (3653.0, -199.9), (3687.6, -179.7)]
    lake_y = 316.3
    last_a = 0.0
    track = TargetTrack()
    end = time.monotonic() + duration
    aiming = False
    locked = 0
    actions = 0
    frames = 0
    last_frame = None
    last_frame_time = 0.0
    period = 1 / 20
    # Compense le redimensionnement et garde une grille plus fine pour les traînées étroites.
    scale = min(1.0, 640 / width)
    cell = 4 if color == "blue" else 8
    area_scale = (scale * 8 / cell)**2
    min_size = max(2, round(min_size * area_scale))
    max_size = round(600 * area_scale)
    capture_time = 0.0

    try:
        if cryonis:
            p.pad(buttons=0x40, ms=450)  # L : active Cryonis, préalablement sélectionné.
            time.sleep(0.65)
        while time.monotonic() < end and actions < max_actions and p.alive:
            now = time.monotonic()
            if ruta:
                pos = p.where()
                if pos is None or now - last_a < 0.35:
                    time.sleep(0.03)
                    continue
                near = min(((pos[0] - x)**2 + (pos[2] - z)**2)**0.5 for x, z in falls)
                if pos[1] < lake_y + 6:
                    if aiming:
                        p.pad(buttons=GUARD, ms=400)
                        aiming = False
                        track = TargetTrack()
                        locked = 0
                        time.sleep(0.4)
                    if pos[1] < lake_y + 3 and near < 22 and now - last_a > 1.0:
                        p.pad(buttons=0x1, ms=250)
                        last_a = now
                        p.log(f"visee : au pied d'une cascade ({near:.0f} m), A")
                    time.sleep(0.05)
                    continue

            img = capture.grab()
            if img is None:
                if aiming and time.monotonic() - last_frame_time > max(0.35, 3 * period):
                    p.pad(buttons=GUARD, ms=400)
                    aiming = False
                    locked = 0
                time.sleep(0.02)
                continue
            if scale < 1:
                img = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.BILINEAR)
            pixels = np.asarray(img)
            signature = pixels[::4, ::4].tobytes()
            sample_time = time.monotonic()
            capture_time += sample_time - now
            if signature == last_frame:
                if aiming and sample_time - last_frame_time > max(0.35, 3 * period):
                    p.pad(buttons=GUARD, ms=400)
                    aiming = False
                    locked = 0
                time.sleep(0.02)
                continue
            if last_frame_time:
                observed = max(1 / 60, min(0.2, sample_time - last_frame_time))
                period = 0.75 * period + 0.25 * observed
            last_frame = signature
            last_frame_time = sample_time
            frames += 1

            mask = mask_for(pixels, color)
            h, w = mask.shape
            mask[:int(h * 0.2), :int(w * 0.15)] = False  # HUD
            mask[int(h * 0.65):, int(w * 0.75):] = False  # mini-carte
            if color == "blue":
                mask[:, :int(w * 0.15)] = False
                mask[:, int(w * 0.85):] = False
                mask[int(h * 0.85):, :] = False
            candidates = [b for b in blobs(mask, cell=cell) if b[2] >= min_size and (color != "blue" or b[2] <= max_size)]
            center = w / 2, h / 2
            target = track.update(candidates, sample_time, period, center)
            if target is None:
                locked = 0
                if aiming:
                    if sample_time - track.time > max(0.3, 3 * period):
                        p.pad(buttons=GUARD, ms=400)
                        aiming = False
                    else:
                        p.pad(buttons=GUARD | ZR, ms=100)
                time.sleep(0.02)
                continue

            ex, ey = target[0] - center[0], target[1] - center[1]
            pulse_ms = round(max(40, min(240, period * 1300)))
            if not cryonis and not aiming:
                p.pad(buttons=GUARD | ZR, ms=pulse_ms)
                aiming = True
                locked = 0
                p.log(f"visee : cible ({target[0]:.0f}, {target[1]:.0f}), ZR")
                # L'entrée en visée déplace la caméra. Exige de nouvelles observations.
                track = TargetTrack()
                time.sleep(max(0.12, period * 2))
                continue

            tolerance = max(6, w * (0.024 if color == "blue" else 0.014))
            within = abs(ex) < tolerance and abs(ey) < tolerance
            locked = locked + 1 if within else 0
            fresh = time.monotonic() - sample_time <= max(0.08, period)
            if locked >= 2 and track.observations >= 2 and fresh:
                p.pad(buttons=0x1 if cryonis else GUARD | FIRE, ms=350)
                actions += 1
                aiming = False
                locked = 0
                track = TargetTrack()
                label = "Cryonis" if cryonis else "tir"
                p.log(f"visee : {label} {actions}, ecart ({ex:.0f}, {ey:.0f}), intervalle {period * 1000:.0f} ms")
                img.save(f"{p.log_file.name[:-4]}_{actions}.png")
                time.sleep(0.6)
                if cryonis and actions < max_actions:
                    p.pad(buttons=0x40, ms=450)
                    time.sleep(0.65)
                continue

            keep_drawn = 0 if cryonis else GUARD | ZR
            if within:
                if aiming:
                    p.pad(buttons=keep_drawn, ms=pulse_ms)
            else:
                gain = 4 / w
                rx = max(-0.75, min(0.75, ex * gain))
                ry = max(-0.75, min(0.75, -ey * gain))
                p.pad(buttons=keep_drawn | RIGHT_STICK, lx=rx * STICK, ly=ry * STICK, ms=pulse_ms)
            time.sleep(max(0.015, period * 0.35))
    finally:
        if aiming:
            p.pad(buttons=GUARD, ms=400)
        p.log(f"visee : {actions} action(s), {frames} images distinctes, {capture_time:.2f} s de capture ({capture.source})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("player", type=int)
    parser.add_argument("duration", type=float, nargs="?", default=60)
    parser.add_argument("color", choices=("pink", "ice", "blue", "ruta", "cryonis"), nargs="?", default="pink")
    parser.add_argument("max_actions", type=int, nargs="?", default=4)
    parser.add_argument("min_size", type=int, nargs="?", default=None)
    args = parser.parse_args()
    if args.player < 1 or args.duration <= 0 or args.max_actions < 1:
        parser.error("joueur, duree et nombre d'actions doivent etre positifs")

    runs = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "build", "runs")
    with open(os.path.join(runs, f"{args.name}_drive.json")) as f:
        state = json.load(f)
    pid = state["pids"][args.player - 1]
    suffix = "" if args.player == 1 else str(args.player)
    log = os.path.join(runs, f"{args.name}_game{suffix}.txt")
    if args.color != "cryonis":
        with open(log, encoding="utf-8", errors="replace") as f:
            if not any(PAD_MARKER in line for line in f):
                parser.error("redemarrer le jeu avec le build de developpement de la visee protegee")

    user32 = ctypes.windll.user32
    user32.SetProcessDPIAware()
    hwnd = find_main_window(pid)
    if hwnd is None or user32.IsIconic(wt.HWND(hwnd)):
        parser.error("la fenetre du jeu doit etre visible")
    rect = wt.RECT()
    if not user32.GetWindowRect(wt.HWND(hwnd), ctypes.byref(rect)):
        parser.error("dimensions de la fenetre indisponibles")
    width, height = rect.right - rect.left, rect.bottom - rect.top
    top, bottom = int(height * 0.115), int(height * 0.915)
    bbox = rect.left, rect.top + top, rect.right, rect.top + bottom
    min_size = args.min_size if args.min_size is not None else (5 if args.color in ("blue", "cryonis") else 25)
    p = Pilot("127.0.0.1", 47800, os.path.join(runs, f"{args.name}_aim.log"), pid)
    p.target = int(state.get("ids", {}).get(str(args.player), args.player))
    p.log(f"visee : fenetre {width}x{height}, mode {args.color}, {args.max_actions} action(s) au maximum")

    flags = 0x0001 | 0x0002 | 0x0010  # ne redimensionne pas, ne deplace pas, ne prend pas le clavier
    topmost = bool(user32.GetWindowLongW(wt.HWND(hwnd), -20) & 0x8)
    capture = None
    try:
        if not topmost and not user32.SetWindowPos(wt.HWND(hwnd), wt.HWND(-1), 0, 0, 0, 0, flags):
            parser.error("impossible de garder la fenetre visible pendant la visee")
        capture = WindowFrames(bbox)
        run(p, capture, args.duration, args.color, args.max_actions, min_size, width)
    finally:
        if capture is not None:
            capture.close()
        if not topmost:
            user32.SetWindowPos(wt.HWND(hwnd), wt.HWND(-2), 0, 0, 0, 0, flags)
        p.sock.close()


if __name__ == "__main__":
    main()
