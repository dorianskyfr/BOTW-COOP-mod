"""Inventorie les mécanismes candidats des 120 sanctuaires de BOTW 1.9.0.

Usage : build/venv/Scripts/python.exe tools/audit_shrines.py build/romfs-1.9.0
La sortie TSV décrit les acteurs placés. La validation en jeu est suivie dans la documentation.
"""

import argparse
import csv
import sys
from pathlib import Path

import oead


MECHANISMS = {
    "electricite": ("DgnObj_Electric", "Electric", "SwitchElectric", "Test_ElectricCable"),
    "hydraulique": ("SwitchWaterWheel", "WaterPump", "DgnObj_DungeonWaterFlow_"),
    "gyroscope": ("DungeonRotateTagGyro", "SwitchGyroTilt"),
    "plateformes": ("DungeonMoveTag", "RailLift", "DgnObj_Hrl_RailLift", "DgnObj_RailLift",
                    "StandLift", "BalanceLift", "BeltConveyor"),
    "flammes": ("SwitchCandlestick", "DgnObj_Fire", "DgnObj_IvyBurn", "DgnObj_Candle",
                 "DgnObj_HangedLamp"),
}


def placed_actors(pack):
    """Lit les placements de la carte de base. Les variantes NoGrudge sont ignorées."""
    prefix = f"Map/CDungeon/{pack.stem}/"
    archive = oead.Sarc(pack.read_bytes())
    names = set()
    maps = 0
    for entry in archive.get_files():
        if not entry.name.startswith(prefix) or not entry.name.endswith(".smubin") or "NoGrudge" in entry.name:
            continue
        data = oead.byml.from_binary(oead.yaz0.decompress(entry.data))
        names.update(str(obj["UnitConfigName"]) for obj in data.get("Objs", []) if "UnitConfigName" in obj)
        maps += 1
    if not maps:
        raise ValueError(f"Carte de {pack.stem} absente de {pack}")
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("romfs", type=Path, help="dossier RomFS BOTW 1.9.0 extrait localement")
    args = parser.parse_args()
    pack_dir = args.romfs / "Pack"
    packs = [pack_dir / f"Dungeon{number:03d}.pack" for number in range(120)]
    missing = [pack.name for pack in packs if not pack.is_file()]
    if missing:
        parser.error(f"Paquets de base manquants dans {pack_dir} : {', '.join(missing)}")

    output = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    output.writerow(("sanctuaire", *MECHANISMS))
    for pack in packs:
        actors = sorted(placed_actors(pack))
        output.writerow((pack.stem, *(
            ", ".join(actor for actor in actors if actor.startswith(prefixes))
            for prefixes in MECHANISMS.values()
        )))


if __name__ == "__main__":
    main()
