"""Bibliotheque de points de reprise coop pour les essais (outil de developpement, jamais distribue).

Chaque point est un couple de sauvegardes coop (J1, J2) range dans build/checkpoints/<id>/j1|j2/, avec un
manifeste (build/checkpoints/manifest.json, recopie lisible dans docs/CHECKPOINTS.md).
Les sources ne sont jamais modifiees : l'outil lit un emplacement coop existant et ecrit une copie.

Nature d'un point (champ "kind") :
  natural   : sauvegarde obtenue en jouant, copiee telle quelle ;
  relocated : sauvegarde naturelle dont seule la position a ete deplacee dans le monde ouvert
              (equivalent d'un trajet ; aucun drapeau ni objet modifie) ;
  prepared  : drapeaux et/ou objets ajoutes pour atteindre directement une mecanique.
              Ce n'est JAMAIS une preuve de progression naturelle.

Usage :
  python tools/checkpoint_lib.py make --id ID --target ruta --stage interieur --kind natural --title "..." \
         --j1 <dossier d'emplacement coop> --j2 <dossier d'emplacement coop> \
         [--pos X Y Z --angle DEG] [--flag NOM=VALEUR ...] [--item NOM:VALEUR[:e] ...] [--note "..."]
         (--pos, --flag, --item s'appliquent aux deux joueurs ; --j1-item / --j2-item a un seul)
  python tools/checkpoint_lib.py install --id ID --player 1|2 --dir <dossier Eden de build/eden> [--replace]
  python tools/checkpoint_lib.py validate --id ID --evidence <chemin> --note "..."
  python tools/checkpoint_lib.py list | verify | doc
"""
import argparse, datetime, hashlib, json, os, shutil, struct, sys, zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prepare_test_inventory as pti  # noqa: E402

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(PROJECT, "build", "checkpoints")
MANIFEST = os.path.join(LIB, "manifest.json")
DOC = os.path.join(PROJECT, "docs", "CHECKPOINTS.md")
GAME_VERSION = "BOTW 1.9.0 (build cd57b23fa4bbad65803d9788c01821ee)"
COOP_ROOT_FILES = ("option.sav", "profile.id", "revision.max", "seeded")
SLOT_FILES = ("game_data.sav", "caption.sav", "caption.jpg", "coop_tx.txt")
TARGETS = ("ruta", "medoh", "rudania", "naboris", "chateau", "ganon", "bete", "sanctuaire", "monde")
STAGES = ("avant-quete", "avant-approche", "interieur", "avant-mecanisme", "avant-boss", "apres-liberation", "libre")


def crc(name):
    return zlib.crc32(name.encode("ascii")) & 0xFFFFFFFF


def sha(path):
    with open(path, "rb") as source:
        return hashlib.sha256(source.read()).hexdigest()


def rel(path):
    return os.path.relpath(os.path.abspath(path), PROJECT).replace("\\", "/")


def offsets(data, name):
    return pti.offsets(data, crc(name))


def get_words(data, name):
    return [struct.unpack_from("<I", data, o + 4)[0] for o in offsets(data, name)]


def put_words(buf, name, words):
    offs = offsets(buf, name)
    if len(offs) != len(words):
        raise SystemExit(f"{name} : {len(offs)} mots dans la sauvegarde, {len(words)} fournis")
    for o, w in zip(offs, words):
        struct.pack_into("<I", buf, o + 4, w & 0xFFFFFFFF)


def f2w(x):
    return struct.unpack("<I", struct.pack("<f", float(x)))[0]


def w2f(w):
    return struct.unpack("<f", struct.pack("<I", w))[0]


def get_string(data, name):
    return b"".join(struct.pack("<I", w) for w in get_words(data, name)).split(b"\0")[0].decode("ascii")


def put_string(buf, name, text):
    n = len(offsets(buf, name))
    raw = text.encode("ascii")
    if len(raw) >= n * 4:
        raise SystemExit(f"{name} : '{text}' trop long")
    raw = raw.ljust(n * 4, b"\0")
    put_words(buf, name, [struct.unpack_from("<I", raw, i * 4)[0] for i in range(n)])


def section(x, z):
    col, row = int((x + 5000) // 1000), int((z + 4000) // 1000) + 1
    if not (0 <= col <= 9 and 1 <= row <= 8):
        raise SystemExit(f"position hors du monde ouvert : {x}, {z}")
    return f"{chr(ord('A') + col)}-{row}"


def summary(data):
    items = pti.read(data)[0]
    pos = [round(w2f(w), 2) for w in get_words(data, "PlayerSavePos")]
    gear = [f"{n} {v}{' (equipe)' if e else ''}" for n, v, e in items if pti.category(n) in (0, 1, 2, 3)]
    food = [f"{n} x{v}" for n, v, e in items if pti.category(n) in (5, 6)]
    return {
        "map": f"{get_string(data, 'PlayerSavePosMapType')}/{get_string(data, 'PlayerSavePosMapName')}",
        "pos": pos,
        "hearts_quarters": get_words(data, "CurrentHart")[0],
        "max_hearts_quarters": get_words(data, "MaxHartValue")[0],
        "terminals_left": {b: get_words(data, f"Counter_Terminal{b}")[0] for b in ("Water", "Wind", "Fire", "Electric")},
        "gear": gear,
        "food": food,
    }


def apply_flag(buf, spec):
    name, value = spec.split("=", 1)
    offs = offsets(buf, name)
    if len(offs) != 1:
        raise SystemExit(f"drapeau {name} : {len(offs)} valeurs (absent ou tableau), refuse")
    word = f2w(value) if "." in value else int(value, 0)
    old = struct.unpack_from("<I", buf, offs[0] + 4)[0]
    struct.pack_into("<I", buf, offs[0] + 4, word & 0xFFFFFFFF)
    return f"{name}: {old} -> {value}"


def build_slot(src_slot, dst_profile, args, player):
    """Copie la racine coop du profil source et l'emplacement choisi en coop/0, puis applique les changements."""
    src_slot = os.path.abspath(src_slot)
    src_coop = os.path.dirname(src_slot)
    if os.path.basename(src_coop) != "coop" or not os.path.isfile(os.path.join(src_slot, "game_data.sav")):
        raise SystemExit(f"{src_slot} n'est pas un emplacement coop (attendu .../coop/<n>/game_data.sav)")
    coop = os.path.join(dst_profile, "coop")
    os.makedirs(os.path.join(coop, "0"))
    for f in COOP_ROOT_FILES:
        if os.path.exists(os.path.join(src_coop, f)):
            shutil.copy2(os.path.join(src_coop, f), os.path.join(coop, f))
    if os.path.isdir(os.path.join(src_coop, "tracker")):
        shutil.copytree(os.path.join(src_coop, "tracker"), os.path.join(coop, "tracker"))
    for f in SLOT_FILES:
        if os.path.exists(os.path.join(src_slot, f)):
            shutil.copy2(os.path.join(src_slot, f), os.path.join(coop, "0", f))
    src_sav = os.path.join(src_slot, "game_data.sav")
    with open(src_sav, "rb") as source:
        data = source.read()
    buf = bytearray(data)
    changes = []
    pos = getattr(args, f"j{player}_pos") or args.pos
    if pos:
        x, y, z = pos
        old = [round(w2f(w), 2) for w in get_words(buf, "PlayerSavePos")]
        put_words(buf, "PlayerSavePos", [f2w(x), f2w(y), f2w(z)])
        if args.angle is not None:
            put_words(buf, "PlayerSavePosAngleYDegree", [f2w(args.angle)])
        oldmap = f"{get_string(buf, 'PlayerSavePosMapType')}/{get_string(buf, 'PlayerSavePosMapName')}"
        # Carte : section du monde ouvert calculee, ou TYPE/NOM donne (ex. CDungeon/Dungeon061).
        maptype, mapname = (getattr(args, f"j{player}_map") or args.map or f"MainField/{section(x, z)}").split("/")
        put_string(buf, "PlayerSavePosMapType", maptype)
        put_string(buf, "PlayerSavePosMapName", mapname)
        changes.append(f"position {oldmap} {old} -> {maptype}/{mapname} {[x, y, z]}")
    for spec in args.flag + (args.j1_flag if player == 1 else args.j2_flag):
        changes.append(apply_flag(buf, spec))
    items = args.item + (args.j1_item if player == 1 else args.j2_item)
    removals = getattr(args, "remove_item", [])
    if items or removals:
        inv, n_offs, v_offs, e_offs = pti.read(bytes(buf))
        for name in removals:
            changes.append(f"objets retires : {name} x{pti.remove(inv, name)}")
        for spec in items:
            parts = spec.split(":")
            pti.insert(inv, parts[0], int(parts[1]), len(parts) > 2 and parts[2] == "e")
        buf = bytearray(pti.write(bytes(buf), inv, n_offs, v_offs, e_offs))
        if items:
            changes.append("objets ajoutes : " + " ".join(items))
    out = os.path.join(coop, "0", "game_data.sav")
    with open(out, "wb") as destination:
        destination.write(buf)
    return {
        "source_slot": rel(src_slot),
        "source_sha256": hashlib.sha256(data).hexdigest(),
        "sha256": sha(out),
        "changes": changes,
        "state": summary(bytes(buf)),
    }


def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST, encoding="utf-8") as source:
            return json.load(source)
    return {"version": 1, "checkpoints": {}}


def save_manifest(m):
    os.makedirs(LIB, exist_ok=True)
    with open(MANIFEST, "w", encoding="utf-8") as destination:
        json.dump(m, destination, indent=1, ensure_ascii=False)
    write_doc(m)


def write_doc(m):
    lines = ["# Bibliotheque de points de reprise coop", "",
             "Outil : `tools/checkpoint_lib.py` (developpement uniquement, exclu des versions distribuees).",
             "Les fichiers sont dans `build/checkpoints/<id>/` (hors git) ; ce document est regenere depuis `manifest.json`.",
             "", "Nature : **natural** = obtenu en jouant ; **relocated** = sauvegarde naturelle deplacee dans le monde ouvert,",
             "sans autre changement ; **prepared** = drapeaux ou objets ajoutes : jamais une preuve de progression naturelle.",
             "Valide en jeu = charge dans l'emulateur avec capture ; sinon le point n'est que fabrique.", ""]
    lines.append("| Id | Cible | Etape | Nature | Valide en jeu | Titre |")
    lines.append("|---|---|---|---|---|---|")
    cps = m["checkpoints"]
    for cid in sorted(cps, key=lambda c: (TARGETS.index(cps[c]["target"]), STAGES.index(cps[c]["stage"]), c)):
        c = cps[cid]
        val = "oui" if c.get("validated") else "non"
        lines.append(f"| `{cid}` | {c['target']} | {c['stage']} | {c['kind']} | {val} | {c['title']} |")
    for cid in sorted(cps):
        c = cps[cid]
        lines += ["", f"## {cid}", "", f"- {c['title']} ({c['kind']}, {c['target']}, {c['stage']}), cree le {c['created']}, {c['game']}."]
        if c.get("note"):
            lines.append(f"- Conditions : {c['note']}")
        for p in ("j1", "j2"):
            s = c[p]
            st = s["state"]
            lines.append(f"- **{p.upper()}** : source `{s['source_slot']}` (SHA-256 `{s['source_sha256'][:16]}...`), "
                         f"copie SHA-256 `{s['sha256']}`.")
            lines.append(f"  Carte {st['map']} {st['pos']}, coeurs {st['hearts_quarters']}/{st['max_hearts_quarters']} quarts, "
                         f"terminaux restants {st['terminals_left']}.")
            lines.append(f"  Equipement : {', '.join(st['gear']) or 'aucun'}. Soins : {', '.join(st['food']) or 'aucun'}.")
            for ch in s["changes"]:
                lines.append(f"  Changement : {ch}.")
        for v in c.get("validated", []):
            lines.append(f"- Valide en jeu le {v['date']} : {v['note']} ([preuve]({os.path.relpath(os.path.join(PROJECT, v['evidence']), os.path.dirname(DOC)).replace(os.sep, '/')}))")
    with open(DOC, "w", encoding="utf-8") as destination:
        destination.write("\n".join(lines) + "\n")


def eden_profile_dir(eden_dir):
    prof = os.path.join(eden_dir, "user", "nand", "system", "save", "8000000000000010", "su", "avators", "profiles.dat")
    b = open(prof, "rb").read()
    folder = "".join(f"{x:02X}" for x in b[0x1f:0x0f:-1])
    return os.path.join(eden_dir, "user", "nand", "user", "save", "0000000000000000", folder, "01007EF00011E000")


def cmd_make(args):
    m = load_manifest()
    if args.id in m["checkpoints"] or os.path.exists(os.path.join(LIB, args.id)):
        raise SystemExit(f"{args.id} existe deja")
    moved = bool(args.pos or args.j1_pos or args.j2_pos)
    edited = bool(args.flag or args.item or args.j1_item or args.j2_item or args.j1_flag or args.j2_flag)
    if (args.map or args.j1_map or args.j2_map) and not moved:
        raise SystemExit("--map demande une position (--pos, --j1-pos ou --j2-pos)")
    if args.kind == "natural" and (moved or edited):
        raise SystemExit("un point natural ne peut pas etre modifie")
    if args.kind == "relocated" and (edited or not moved):
        raise SystemExit("relocated : seule la position change ; utiliser --kind prepared")
    if args.prepared_source and (args.kind != "prepared" or not args.note.strip()):
        raise SystemExit("--prepared-source demande --kind prepared et une note de provenance")
    if args.kind == "prepared" and not (moved or edited or args.prepared_source):
        raise SystemExit("prepared sans changement : decrire la preparation d'origine avec --prepared-source et --note")
    entry = {"title": args.title, "target": args.target, "stage": args.stage, "kind": args.kind, "note": args.note,
             "created": datetime.date.today().isoformat(), "game": GAME_VERSION}
    try:
        for p, src in (("j1", args.j1), ("j2", args.j2)):
            entry[p] = build_slot(src, os.path.join(LIB, args.id, p, "01007EF00011E000"), args, int(p[1]))
    except BaseException:
        shutil.rmtree(os.path.join(LIB, args.id), ignore_errors=True)
        raise
    m["checkpoints"][args.id] = entry
    save_manifest(m)
    print(json.dumps(entry, indent=1, ensure_ascii=False))


def cmd_install(args):
    m = load_manifest()
    if args.id not in m["checkpoints"]:
        raise SystemExit(f"{args.id} inconnu")
    eden = os.path.abspath(os.path.join(PROJECT, "build", "eden", args.dir))
    if not os.path.isdir(eden):
        raise SystemExit(f"{eden} absent : le creer avec New-EdenTestDir (tools/new-eden-dir.ps1)")
    dst = eden_profile_dir(eden)
    coop = os.path.join(dst, "coop")
    if os.path.exists(coop):
        if not args.replace:
            raise SystemExit(f"{coop} existe : --replace pour le remplacer (dossier d'essai uniquement)")
        shutil.rmtree(coop)
    src = os.path.join(LIB, args.id, f"j{args.player}", "01007EF00011E000", "coop")
    shutil.copytree(src, coop)
    got = sha(os.path.join(coop, "0", "game_data.sav"))
    want = m["checkpoints"][args.id][f"j{args.player}"]["sha256"]
    if got != want:
        raise SystemExit("empreinte differente apres copie")
    print(f"{args.id} J{args.player} installe dans {rel(coop)} (SHA-256 verifiee)")


def cmd_validate(args):
    m = load_manifest()
    c = m["checkpoints"][args.id]
    c.setdefault("validated", []).append({"date": datetime.date.today().isoformat(), "evidence": args.evidence, "note": args.note})
    save_manifest(m)


def cmd_remove(args):
    """Retire un point defectueux (sa copie de bibliotheque uniquement ; les sources ne sont pas touchees)."""
    m = load_manifest()
    if args.id not in m["checkpoints"]:
        raise SystemExit(f"{args.id} inconnu")
    if m["checkpoints"][args.id].get("validated") and not args.force:
        raise SystemExit(f"{args.id} a ete valide en jeu : --force pour le retirer quand meme")
    shutil.rmtree(os.path.join(LIB, args.id), ignore_errors=True)
    del m["checkpoints"][args.id]
    m.setdefault("removed", []).append({"id": args.id, "date": datetime.date.today().isoformat(), "reason": args.reason})
    save_manifest(m)
    print(f"{args.id} retire : {args.reason}")


def cmd_verify(_):
    m = load_manifest()
    bad = 0
    for cid, c in m["checkpoints"].items():
        for p in ("j1", "j2"):
            f = os.path.join(LIB, cid, p, "01007EF00011E000", "coop", "0", "game_data.sav")
            ok = os.path.exists(f) and sha(f) == c[p]["sha256"]
            bad += not ok
            print(f"{'ok ' if ok else 'ERR'} {cid} {p}")
    sys.exit(1 if bad else 0)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    mk = sub.add_parser("make")
    mk.add_argument("--id", required=True)
    mk.add_argument("--title", required=True)
    mk.add_argument("--target", required=True, choices=TARGETS)
    mk.add_argument("--stage", required=True, choices=STAGES)
    mk.add_argument("--kind", required=True, choices=("natural", "relocated", "prepared"))
    mk.add_argument("--prepared-source", action="store_true", help="conserve la nature prepared d'un point deja prepare")
    mk.add_argument("--j1", required=True)
    mk.add_argument("--j2", required=True)
    mk.add_argument("--pos", nargs=3, type=float)
    mk.add_argument("--j1-pos", nargs=3, type=float)
    mk.add_argument("--j2-pos", nargs=3, type=float)
    mk.add_argument("--map", help="TYPE/NOM de la carte de --pos (defaut : MainField/<section>)")
    mk.add_argument("--j1-map")
    mk.add_argument("--j2-map")
    mk.add_argument("--angle", type=float)
    for o in ("--flag", "--item", "--j1-item", "--j2-item", "--j1-flag", "--j2-flag", "--remove-item"):
        mk.add_argument(o, action="append", default=[])
    mk.add_argument("--note", default="")
    ins = sub.add_parser("install")
    ins.add_argument("--id", required=True)
    ins.add_argument("--player", type=int, choices=(1, 2), required=True)
    ins.add_argument("--dir", required=True)
    ins.add_argument("--replace", action="store_true")
    va = sub.add_parser("validate")
    va.add_argument("--id", required=True)
    va.add_argument("--evidence", required=True)
    va.add_argument("--note", required=True)
    rm = sub.add_parser("remove")
    rm.add_argument("--id", required=True)
    rm.add_argument("--reason", required=True)
    rm.add_argument("--force", action="store_true")
    sub.add_parser("verify")
    sub.add_parser("list")
    sub.add_parser("doc")
    args = ap.parse_args()
    if args.cmd == "make":
        cmd_make(args)
    elif args.cmd == "install":
        cmd_install(args)
    elif args.cmd == "validate":
        cmd_validate(args)
    elif args.cmd == "verify":
        cmd_verify(args)
    elif args.cmd == "remove":
        cmd_remove(args)
        write_doc(load_manifest())
    elif args.cmd == "doc":
        write_doc(load_manifest())
    else:
        for cid, c in load_manifest()["checkpoints"].items():
            print(f"{cid:34} {c['target']:10} {c['stage']:16} {c['kind']:9} {'valide' if c.get('validated') else '-'}  {c['title']}")


if __name__ == "__main__":
    main()
