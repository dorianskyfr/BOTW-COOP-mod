"""Prepare l'inventaire d'une COPIE de sauvegarde BOTW 1.9.0 pour un profil d'essai jetable.

Ce n'est pas une progression naturelle : les objets ajoutes sont consignes dans un fichier
`<sortie>.prepare.txt` a cote de la copie, et la sauvegarde source n'est jamais modifiee.
La vie (actuelle et maximale), les drapeaux et la position ne sont pas touches.

Usage :
  python tools/prepare_test_inventory.py <source game_data.sav> <sortie game_data.sav> NOM:VALEUR[:e] ...
    VALEUR : quantite (materiaux, fleches) ou durabilite x 100 (armes, arcs, boucliers), comme le jeu.
    :e     : equiper l'objet (l'objet deja equipe de la meme categorie est desequipe).
  python tools/prepare_test_inventory.py <game_data.sav> --list

Format (voir save_flags.py) : paires (CRC32, valeur) ; PorchItem = 420 noms de 64 octets (16 mots),
PorchItem_Value1 et PorchItem_EquipFlag = 420 valeurs. Les objets sont ranges par categorie, dans
l'ordre de l'inventaire du jeu. Les bonus (PorchSword_FlagSp...) et les effets des plats (CookEffect*)
sont indexes dans leur categorie : l'outil refuse d'inserer avant une arme, un arc ou un bouclier
existant, et n'insere jamais de plat, pour ne pas decaler ces tableaux.
"""
import os
import struct
import sys
import zlib

SLOTS = 420
ARROW_ORDER = ["NormalArrow", "FireArrow", "IceArrow", "ElectricArrow", "BombArrow_A", "AncientArrow"]


def arrow_name(name):
    # Anciennes commandes du banc. Le jeu ignore "BombArrow" et affiche un carquois vide.
    return "BombArrow_A" if name == "BombArrow" else name


def crc(name):
    return zlib.crc32(name.encode("ascii")) & 0xFFFFFFFF


def category(name):
    if name.startswith(("Weapon_Sword", "Weapon_Lsword", "Weapon_Spear")):
        return 0
    if name.startswith("Weapon_Bow"):
        return 1
    if arrow_name(name) in ARROW_ORDER:
        return 2
    if name.startswith("Weapon_Shield"):
        return 3
    if name.startswith("Armor_"):
        return 4
    if name.startswith("Item_Cook") or name.startswith("Item_Roast") or name.startswith("Item_Boiled"):
        return 6
    if name.startswith("Item_") or name.startswith("Animal_"):
        return 5
    return 7  # objets importants (Obj_*, PlayerStole2...)


def offsets(data, h):
    return [off for off in range(0x0C, len(data) - 7, 8) if struct.unpack_from("<I", data, off)[0] == h]


def read(data):
    name_offs = offsets(data, crc("PorchItem"))
    val_offs = offsets(data, crc("PorchItem_Value1"))
    eq_offs = offsets(data, crc("PorchItem_EquipFlag"))
    if len(name_offs) != SLOTS * 16 or len(val_offs) != SLOTS or len(eq_offs) != SLOTS:
        raise SystemExit("format inattendu (PorchItem, Value1 ou EquipFlag)")
    items = []
    for i in range(SLOTS):
        raw = b"".join(data[o + 4:o + 8] for o in name_offs[i * 16:(i + 1) * 16])
        name = raw.split(b"\0", 1)[0].decode("ascii")
        if name:
            value = struct.unpack_from("<I", data, val_offs[i] + 4)[0]
            equip = struct.unpack_from("<I", data, eq_offs[i] + 4)[0]
            items.append([name, value, equip])
    return items, name_offs, val_offs, eq_offs


def write(data, items, name_offs, val_offs, eq_offs):
    out = bytearray(data)
    for i in range(SLOTS):
        name, value, equip = items[i] if i < len(items) else ("", 0, 0)
        raw = name.encode("ascii").ljust(64, b"\0")
        for k in range(16):
            out[name_offs[i * 16 + k] + 4:name_offs[i * 16 + k] + 8] = raw[k * 4:k * 4 + 4]
        struct.pack_into("<I", out, val_offs[i] + 4, value)
        struct.pack_into("<I", out, eq_offs[i] + 4, equip)
    return bytes(out)


def remove(items, name):
    """Retire tous les exemplaires de name (points prepares : remplacer un equipement sans depasser la
    capacite de la sacoche, par exemple 5 arcs). Rend le nombre retire."""
    kept = [item for item in items if item[0] != name]
    removed = len(items) - len(kept)
    items[:] = kept
    return removed


def insert(items, name, value, equip):
    name = arrow_name(name)
    cat = category(name)
    if cat == 6:
        raise SystemExit(f"{name} : les plats ont des effets indexes, utiliser des materiaux")
    if equip:
        for item in items:
            if category(item[0]) == cat and cat in (0, 1, 3):
                item[2] = 0
            # Armures : une seule piece equipee par partie du corps (_Head, _Upper, _Lower).
            if cat == 4 and category(item[0]) == 4 and item[0].rsplit("_", 1)[-1] == name.rsplit("_", 1)[-1]:
                item[2] = 0
    if cat == 2 and equip:
        # Un seul type de fleches equipe : sans cela le carquois equipe peut etre vide (essai aim1 :
        # J1 gardait ElectricArrow a 0 et tirait a vide).
        for item in items:
            if category(item[0]) == 2:
                item[2] = 0
    if cat == 2 or cat == 5:
        for item in items:
            if arrow_name(item[0]) == name:
                item[0] = name
                item[1] = min(999, item[1] + value)
                if equip:
                    item[2] = 1
                return
    # Position : apres le dernier objet de la meme categorie (ou des categories precedentes).
    pos = 0
    for i, item in enumerate(items):
        c = category(item[0])
        if c < cat or (c == cat and (cat != 2 or ARROW_ORDER.index(arrow_name(item[0])) < ARROW_ORDER.index(name))):
            pos = i + 1
    items.insert(pos, [name, value, 1 if equip else 0])


def main():
    if len(sys.argv) == 3 and sys.argv[2] == "--list":
        for name, value, equip in read(open(sys.argv[1], "rb").read())[0]:
            print(f"{name:28} {value:10} {'equipe' if equip else ''}")
        return 0
    src, dst, specs = sys.argv[1], sys.argv[2], sys.argv[3:]
    if os.path.abspath(src) == os.path.abspath(dst):
        raise SystemExit("la source n'est jamais modifiee : choisir une autre sortie")
    data = open(src, "rb").read()
    items, name_offs, val_offs, eq_offs = read(data)
    before = [list(i) for i in items]
    for spec in specs:
        parts = spec.split(":")
        insert(items, parts[0], int(parts[1]), len(parts) > 2 and parts[2] == "e")
    if len(items) > SLOTS:
        raise SystemExit("inventaire plein")
    # Garde : les armes, arcs et boucliers deja presents gardent leur rang dans leur categorie.
    for cat in (0, 1, 3):
        old = [i[0] for i in before if category(i[0]) == cat]
        new = [i[0] for i in items if category(i[0]) == cat]
        if new[:len(old)] != old:
            raise SystemExit(f"categorie {cat} : rang des objets existants modifie")
    if any(i[0] != j[0] for i, j in zip([x for x in before if category(x[0]) == 6], [x for x in items if category(x[0]) == 6])):
        raise SystemExit("plats decales")
    open(dst, "wb").write(write(data, items, name_offs, val_offs, eq_offs))
    with open(dst + ".prepare.txt", "w", encoding="utf-8") as f:
        f.write(f"Inventaire PREPARE pour un essai (pas une progression naturelle).\nSource : {src}\n")
        f.write("Ajouts : " + " ".join(specs) + "\nInventaire obtenu :\n")
        for name, value, equip in items:
            f.write(f"  {name} {value}{' equipe' if equip else ''}\n")
    print(f"{len(items)} objets ecrits dans {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
