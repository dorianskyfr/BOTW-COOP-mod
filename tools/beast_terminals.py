"""Terminaux des quatre Creatures divines, lus dans la RomFS 1.9.0 (lecture seule).

Pour chaque Creature : chaque objet dont le nom contient "Terminal", sa position (repere du
donjon), et la cible de chacun de ses liens (nom d'unite resolu). Aussi : point de reprise du
donjon (DungeonResetPosTag) et objets de rotation (DungeonRotateTag*).

Usage : python tools/beast_terminals.py [--romfs build/romfs-1.9.0] > docs/BETES_TERMINAUX.md
Necessite le paquet oead (pip install oead).
"""
import argparse
import os
import sys

import oead

BEASTS = [
    ("RemainsWater", "Vah Ruta"),
    ("RemainsWind", "Vah Medoh"),
    ("RemainsFire", "Vah Rudania"),
    ("RemainsElectric", "Vah Naboris"),
]


def load_objs(pack_path):
    sarc = oead.Sarc(open(pack_path, "rb").read())
    objs = {}
    for f in sarc.get_files():
        if f.name.endswith("_Static.smubin") or f.name.endswith("_Dynamic.smubin"):
            root = oead.byml.from_binary(oead.yaz0.decompress(bytes(f.data)))
            for o in root.get("Objs", []):
                objs[int(o["HashId"])] = o
    return objs


def fmt_pos(o):
    return "(" + ", ".join(f"{float(x):.2f}" for x in o["Translate"]) + ")"


def links_of(o, objs):
    out = []
    for link in o.get("LinksToObj", []):
        dest = int(link["DestUnitHashId"])
        target = objs.get(dest)
        name = str(target["UnitConfigName"]) if target is not None else "?"
        out.append(f"{link['DefinitionName']} -> {name} ({dest})")
    return "<br>".join(out) if out else "-"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--romfs", default=os.path.join("build", "romfs-1.9.0"))
    args = ap.parse_args()
    w = sys.stdout.write
    w("# Terminaux des Creatures divines (RomFS 1.9.0)\n\n")
    w("Genere par `tools/beast_terminals.py` : donnees lues dans les paquets "
      "`Pack/Remains*.pack`, rien n'est deduit ni verifie en jeu. Positions dans le repere du "
      "donjon. Les HashId servent aux messages de drapeaux et d'objets du module.\n")
    for pack, label in BEASTS:
        objs = load_objs(os.path.join(args.romfs, "Pack", pack + ".pack"))
        terms = sorted((o for o in objs.values() if "Terminal" in str(o["UnitConfigName"])),
                       key=lambda o: (str(o["UnitConfigName"]), int(o["HashId"])))
        w(f"\n## {label} (`{pack}`) : {len(terms)} objets\n\n")
        w("| Unite | HashId | Position | Liens |\n|---|---|---|---|\n")
        for o in terms:
            w(f"| {o['UnitConfigName']} | {int(o['HashId'])} | {fmt_pos(o)} | {links_of(o, objs)} |\n")
        extra = sorted((o for o in objs.values()
                        if str(o["UnitConfigName"]).startswith(("DungeonResetPosTag", "DungeonRotateTag"))),
                       key=lambda o: str(o["UnitConfigName"]))
        if extra:
            w("\nReprise et rotation :\n\n")
            for o in extra:
                w(f"- {o['UnitConfigName']} {int(o['HashId'])} en {fmt_pos(o)} ; liens : {links_of(o, objs)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
