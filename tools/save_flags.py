"""Lecture seule d'une sauvegarde BOTW 1.9.0 (game_data.sav) : drapeaux par nom et objets de l'inventaire.

Format (GameData) : en-tete de 0x0C octets puis des paires (hachage CRC32 du nom, valeur) de 4 + 4 octets,
dans l'ordre des drapeaux. Un tableau repete son hachage pour chaque element ; une chaine de 64 octets
occupe 16 paires de 4 caracteres (PorchItem). La sauvegarde n'est jamais modifiee.

Usage :
  python tools/save_flags.py <game_data.sav> flag <nom> [<nom> ...]   valeur(s) du drapeau (entier ou flottant brut)
  python tools/save_flags.py <game_data.sav> item <motif>             objets de l'inventaire dont le nom contient le motif
  python tools/save_flags.py <game_data.sav> hash <hex8> [...]        valeurs par hachage (drapeaux sans nom connu)
"""
import struct
import sys
import zlib


def read_pairs(path):
    data = open(path, "rb").read()
    out = []
    for off in range(0x0C, len(data) - 7, 8):
        h, v = struct.unpack_from("<II", data, off)
        out.append((h, v))
    return out


def crc(name):
    return zlib.crc32(name.encode("ascii")) & 0xFFFFFFFF


def values(pairs, h):
    return [v for k, v in pairs if k == h]


def porch(pairs):
    """Noms de l'inventaire (PorchItem) et quantites (PorchItem_Value1), dans l'ordre des emplacements."""
    raw = values(pairs, crc("PorchItem"))
    names = []
    for i in range(0, len(raw) - 15, 16):
        b = b"".join(struct.pack("<I", w) for w in raw[i:i + 16])
        names.append(b.split(b"\0", 1)[0].decode("ascii", "replace"))
    counts = values(pairs, crc("PorchItem_Value1"))
    return [(n, counts[i] if i < len(counts) else None) for i, n in enumerate(names) if n]


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    pairs = read_pairs(sys.argv[1])
    mode, args = sys.argv[2], sys.argv[3:]
    if mode == "flag":
        for name in args:
            vs = values(pairs, crc(name))
            print(f"{name} ({crc(name):08x}) = {vs[0] if len(vs) == 1 else vs if vs else 'absent'}")
    elif mode == "hash":
        for a in args:
            vs = values(pairs, int(a, 16))
            print(f"{a} = {vs[0] if len(vs) == 1 else vs if vs else 'absent'}")
    elif mode == "item":
        for n, c in porch(pairs):
            if args[0].lower() in n.lower():
                print(f"{n} : {c}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
