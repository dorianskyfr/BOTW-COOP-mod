"""Visée de l'exercice de Teba avec la manette de développement et la caméra réelle.

python tools/flight_aim.py NOM 1 --list
python tools/flight_aim.py NOM 1 --targets 2 --resume --glide --pause

Déclencher l'exercice en jeu avant toute commande. Les numéros suivent l'altitude
décroissante. Un ordre de tir ne démontre ni l'impact ni la réussite de la quête.
"""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import time

from combat_aim import rate_stick
from pilot import Pilot, STICK, PLUS, X
from ruta_aim import CAMERA_STICK, FIRE, GUARD, ZR, Sample

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "build" / "runs"


def flight_targets(objects):
    """Limiter le choix aux cibles créées par la quête, en excluant le mini-jeu voisin."""
    links = {int(link["DestUnitHashId"])
             for obj in objects if obj["UnitConfigName"] == "LinkTagAnd"
             and obj.get("!Parameters", {}).get("SaveFlag") == "Wind_Relic_TargetONOFF"
             for link in obj.get("LinksToObj", []) if link["DefinitionName"] == "Create"}
    targets = [(int(obj["HashId"]), tuple(map(float, obj["Translate"]))) for obj in objects
               if int(obj["HashId"]) in links and obj["UnitConfigName"] == "TwnObj_FlightTraningTarget_A_01"]
    return sorted(targets, key=lambda x: (-x[1][1], x[0]))


def load_targets(romfs):
    import oead

    pack = oead.Sarc((romfs / "Pack" / "TitleBG.pack").read_bytes())
    entry = pack.get_file("Map/MainField/B-2/B-2_Static.smubin")
    targets = flight_targets(oead.byml.from_binary(oead.yaz0.decompress(entry.data))["Objs"])
    if len(targets) != 15:
        raise ValueError(f"{len(targets)} cibles de quête trouvées au lieu de 15")
    return targets


def in_range(point):
    """Marge de sécurité du pilote autour du terrain d'exercice."""
    x, y, z = point
    return 125 < y < 298 and math.hypot(x + 3844.93, z + 2291.72) < 75


# mdh12b, arc 033 en vol. Le repère de placement est au-dessus du disque.
def aim(sample, point, drop=0.0, lift=-2.0):
    if sample.busy or not sample.view:
        return None
    x, y, z = point
    distance = math.dist(sample.player, point)
    return sample.project((x, y + lift + drop * distance**2, z))


@dataclass
class AimLock:
    last: float = -1
    us: int = -1
    visit: int = -1
    aligned: bool = False

    def ready(self, sample, now, centered):
        fresh = (self.visit == sample.visit and 0 < now - self.last < 0.23
                 and 0 < sample.us - self.us < 230_000)
        fire = fresh and self.aligned and centered
        self.aligned = centered and sample.us != self.us
        self.last, self.us, self.visit = now, sample.us, sample.visit
        return fire


def read(pilot):
    batch = pilot.read_ruta(0.13)
    if batch and time.monotonic() - batch[-1][0] < 0.2:
        return Sample.parse(batch[-1][1])
    return None


def shoot(pilot, visit, key, point, args):
    lock = AimLock()
    start = time.monotonic()
    report = start
    while pilot.alive and time.monotonic() - start < args.seconds:
        s = read(pilot)
        now = time.monotonic()
        if not s:
            continue
        if s.visit != visit or not in_range(s.player):
            break
        projected = aim(s, point, args.drop, args.lift)
        if projected is None:
            break
        yaw, pitch, screen = projected
        if now >= report:
            pos = tuple(round(v, 2) for v in s.player)
            pilot.log(f"cible {key:08x}, Link {pos}, écarts {yaw:+.3f} {pitch:+.3f}, champ {s.fovy:.2f}")
            report = now + 1
        aligned = (screen and abs(screen[0]) * s.aspect < args.tolerance
                   and abs(screen[1]) < args.tolerance and now - start > 0.9)
        if lock.ready(s, now, bool(aligned)):
            pilot.pad(GUARD | FIRE, ms=260)
            pilot.log(f"ordre de tir {key:08x} à {math.dist(s.player, point):.1f} m, écarts {screen[0]:+.3f} {screen[1]:+.3f}")
            time.sleep(0.65)
            return True
        pilot.pad(GUARD | ZR | CAMERA_STICK, lx=STICK * rate_stick(yaw, args.gain),
                  ly=STICK * rate_stick(pitch, args.gain), ms=100)
    pilot.pad(GUARD, ms=200)
    pilot.log(f"arrêt avant tir {key:08x}")
    time.sleep(0.5)
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("session")
    parser.add_argument("player", type=int, choices=(1, 2))
    parser.add_argument("--romfs", type=Path, default=ROOT / "build" / "romfs-1.9.0")
    parser.add_argument("--port", type=int, default=47800)
    parser.add_argument("--targets", type=int, nargs="+", choices=range(1, 16))
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--resume", action="store_true", help="fermer le menu + au départ")
    parser.add_argument("--pause", action="store_true", help="demander le menu + en fin de séquence")
    parser.add_argument("--glide", action="store_true", help="ouvrir la paravoile après chaque tir en vol")
    parser.add_argument("--seconds", type=float, default=5.0)
    parser.add_argument("--gain", type=float, default=4.5)
    parser.add_argument("--drop", type=float, default=0.0)
    parser.add_argument("--lift", type=float, default=-2.0)
    parser.add_argument("--tolerance", type=float, default=0.034)
    args = parser.parse_args()
    targets = load_targets(args.romfs)
    if args.list:
        for i, (key, pos) in enumerate(targets, 1):
            print(i, f"{key:08x}", tuple(round(x, 2) for x in pos))
        return
    if not args.targets or not (1 <= args.seconds <= 15 and 0 < args.gain < 15 and 0 < args.tolerance < 0.1
                                and -5 <= args.lift <= 5 and 0 <= args.drop < 0.02):
        parser.error("cibles ou paramètres de visée absents ou hors limites")
    if Path(args.session).name != args.session:
        parser.error("nom de session invalide")
    config = json.loads((RUNS / f"{args.session}_drive.json").read_text(encoding="utf-8"))
    pilot = Pilot("127.0.0.1", args.port, RUNS / f"{args.session}_vol{args.player}.log",
                  config["pids"][args.player - 1])
    try:
        pilot.target = config.get("ids", {}).get(str(args.player), args.player)
        pilot.subscribe_ruta()
        for _ in range(20):
            first = read(pilot)
            if first:
                break
        if not first or not in_range(first.player) or first.busy:
            raise SystemExit("aucun joueur disponible sur le terrain")
        if args.resume:
            pilot.pad(PLUS, ms=150)
            time.sleep(0.6)
        for index in args.targets:
            if not shoot(pilot, first.visit, *targets[index - 1], args):
                break
            if args.glide:
                pilot.pad(X, ms=140)
                time.sleep(1.3)
        if args.pause:
            pilot.pad(PLUS, ms=160)
            time.sleep(0.35)
    finally:
        pilot.alive = False
        pilot.sock.close()
        pilot.log_file.close()


if __name__ == "__main__":
    main()
