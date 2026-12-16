"""Compare deux sauvegardes BOTW 1.9.0 (game_data.sav) en lecture seule : drapeaux nommes dont la valeur differe.

Usage : python -I tools/save_diff.py A.sav B.sav [motif regex] [--catalog build/gamedata/flags.tsv]
Les noms viennent du catalogue (premiere colonne de flags.tsv). Seule la premiere valeur de chaque
hachage est comparee (les tableaux et chaines ne sont pas detailles). Aucune sauvegarde n'est modifiee.
"""
import argparse
import re
import struct
import zlib
from pathlib import Path


def read_pairs(path):
    data = Path(path).read_bytes()
    out = {}
    for off in range(0x0C, len(data) - 7, 8):
        h, v = struct.unpack_from("<II", data, off)
        out.setdefault(h, v)
    return out


def names(catalog):
    for line in Path(catalog).read_text(encoding="utf-8", errors="replace").splitlines():
        cols = line.split("\t")
        name = cols[1].strip() if len(cols) > 1 else ""
        if name and name != "name":
            yield name


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("a")
    cli.add_argument("b")
    cli.add_argument("pattern", nargs="?", default=".")
    cli.add_argument("--catalog", default="build/gamedata/flags.tsv")
    args = cli.parse_args()
    a, b = read_pairs(args.a), read_pairs(args.b)
    rx = re.compile(args.pattern)
    for name in names(args.catalog):
        if not rx.search(name):
            continue
        h = zlib.crc32(name.encode()) & 0xFFFFFFFF
        va, vb = a.get(h), b.get(h)
        if va != vb:
            print(f"{name}\t{va}\t{vb}")


if __name__ == "__main__":
    main()
