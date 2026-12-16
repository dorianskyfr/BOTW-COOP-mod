"""Etapes collectives des quetes : une action faite par un joueur fait avancer la quete des autres.

Le partage ordinaire (build_sync_flags.py) recopie un drapeau a la fois. Une etape de quete en ecrit
plusieurs a la fois, avec des remises a zero (le canon tire n'est plus � pret �, Yunobo cesse de
suivre...). Recopier seulement les mises a 1 laisse l'autre joueur dans un etat que le jeu ne produit
jamais.

Une etape est decrite ici par :
  - son declencheur : le drapeau que le jeu pose a la fin de l'action (Fire_Relic_Battle2ndAttack...).
    Lui seul circule sur le reseau, comme un drapeau partage ordinaire : le relais le garde en memoire
    et le rejoue au joueur qui arrive ou se reconnecte ;
  - ses ecritures : les drapeaux que le jeu a changes chez celui qui a agi, releves par comparaison de
    sauvegardes avant et apres l'action (tools/save_diff.py, NOTES). Chez le destinataire, le plugin
    applique les etapes manquantes dans l'ordre, une fois qu'aucun evenement n'est en cours, puis pose le
    declencheur. Une etape deja faite localement n'est pas rejouee (actions simultanees sans doublon).
  - la chaine porte un prerequis (la quete a ete acceptee par le destinataire) : sans lui, rien n'est
    applique et l'etape reste en attente.

Ne sont pas recopies : ce qui depend du joueur (sifflet, cheval enregistre, fleches ramassees, compteurs
d'ennemis, heure) et l'entree elle-meme (Enter_RemainsFire, FirstMessage_..., IsPlayed_Demo705_0), que
le jeu pose quand le joueur entre et voit la scene de Daruk.

Sortie : l'include C++ du plugin (hachages CRC32 seulement). Le module est aussi lu par
audit_quest_objects.py : les drapeaux ecrits par une etape sont coherents chez les joueurs, donc les
objets de carte qui en dependent (sentinelles de l'approche de Rudania...) peuvent etre partages.

Usage : python -I tools\\collective_steps.py [plugin\\overlay\\source\\program\\collective_steps.inc]
"""
import os
import sys
import zlib

# Rudania (Fire_Relic), d'apres les sauvegardes de reference de J1 (rdn5 a rdn8, decembre 2026) :
# rudania-moblins-vaincus -> rudania-pont-abaisse -> rudania-canon1-j1 -> rudania-canon2-j1 -> entree.
CHAINS = [
    {
        "name": "Rudania",
        "requires": "Fire_Relic_Ready",
        "stage": "MainFieldDungeon/RemainsFire",
        # Entree commune : permise quand la derniere etape est faite ; scene d'entree jouee par le jeu.
        "entered": "Enter_RemainsFire",
        "entry_event": ("Demo705_0", "EnterRemainFire"),
        "entry_played": "IsPlayed_Demo705_0",
        "steps": [
            ("pont abaisse", "Fire_Relic_Bridge", [
                "Fire_Relic_Bridge_Enemy_A_Die", "Fire_Relic_Bridge_Enemy_B_Die",
                "Fire_Relic_GoDeathMt", "Fire_Relic_NPC020_Follow", "Fire_Relic_DeathBridgeONOFF",
                "Fire_Relic_DemoArea_Demo346_4", "IsPlayed_Demo346_3", "Fire_Relic_BattlePlaying_AreaInAppear",
            ], []),
            ("canon 1", "Fire_Relic_Battle1stAttack", [
                "Fire_Relic_Battle", "Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon1st",
                "Fire_Relic_BattlePlaying_HintArea1_OFF", "Fire_Relic_DeathMt_Wind_OFF", "Fire_Relic_Demo346_4",
                "Fire_Relic_Demo346_4_1st", "Fire_Relic_FireRelicONOFF", "Fire_Relic_Rready_NPC020_Wink",
                "Fire_Relic_WhistleMessage", "Fire_Relic_YunboStopGo", "IsPlayed_Demo346_4", "IsPlayed_Demo346_6",
            ], ["Fire_Relic_DeathMT_Cannon1"]),
            ("canon 2", "Fire_Relic_Battle2ndAttack", [
                "Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon2nd",
            ], ["Fire_Relic_DeathMT_Cannon2", "Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon1st"]),
            ("canon 3", "Fire_Relic_Battle3rdAttack", [
                "Fire_Relic_BattlePlaying", "Fire_Relic_StopForever_VolcanicPlume", "IsPlayed_Demo114_0",
            ], ["Fire_Relic_DeathMT_Cannon3", "Fire_Relic_NPC020_Follow", "Fire_Relic_YunboStopGo",
                "Fire_Relic_BattlePlaying_AreaInAppear", "Fire_Relic_BattlePlaying_ForceSavePos_YunBo_Cannon2nd"]),
        ],
    },
]


def crc(name):
    return zlib.crc32(name.encode()) & 0xFFFFFFFF


def step_flags():
    """Drapeaux rendus coherents entre les joueurs par les etapes (declencheurs et ecritures)."""
    names = set()
    for chain in CHAINS:
        for _, trigger, sets, clears in chain["steps"]:
            names.add(trigger)
            names.update(sets)
            names.update(clears)
    return names


def check(catalog_names=None):
    seen = {}
    for chain in CHAINS:
        for label, trigger, sets, clears in chain["steps"]:
            if trigger in sets or trigger in clears or set(sets) & set(clears):
                raise SystemExit(f"{chain['name']} {label} : drapeau a la fois pose et remis a zero")
            if trigger in seen:
                raise SystemExit(f"declencheur en double : {trigger}")
            seen[trigger] = label
    if catalog_names is not None:
        wanted = step_flags() | {c[k] for c in CHAINS for k in ("requires", "entered", "entry_played")}
        missing = sorted(wanted - catalog_names)
        if missing:
            raise SystemExit(f"absents du catalogue GameData : {missing}")


def render():
    out = ["/* Genere par tools/collective_steps.py : etapes collectives des quetes (hachages CRC32). */"]
    writes, steps, chains = [], [], []
    for c, chain in enumerate(CHAINS):
        first_step = len(steps)
        for label, trigger, sets, clears in chain["steps"]:
            first = len(writes)
            writes += [(crc(n), 1, n) for n in sets] + [(crc(n), 0, n) for n in clears]
            steps.append((c, f"{chain['name']} {label}", crc(trigger), trigger, first, len(writes) - first))
        ev, entry = chain["entry_event"]
        chains.append((chain["name"], crc(chain["requires"]), chain["stage"], crc(chain["entered"]), ev, entry,
                       crc(chain["entry_played"]), first_step, len(steps) - first_step))
    out.append("constexpr CollectiveWrite CollectiveWrites[] = {")
    out += [f"    {{ 0x{h:08x}, {v} }}, /* {n} */" for h, v, n in writes]
    out.append("};")
    out.append("constexpr CollectiveStep CollectiveSteps[] = {")
    out += [f"    {{ {c}, \"{label}\", 0x{h:08x}, {first}, {count} }}, /* {t} */"
            for c, label, h, t, first, count in steps]
    out.append("};")
    out.append("constexpr CollectiveChain CollectiveChains[] = {")
    out += [f"    {{ \"{n}\", 0x{req:08x}, \"{stage}\", 0x{ent:08x}, \"{ev}\", \"{entry}\", 0x{played:08x}, {fs}, {ns} }},"
            for n, req, stage, ent, ev, entry, played, fs, ns in chains]
    out.append("};")
    return "\n".join(out) + "\n"


def main(out=None):
    catalog = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "gamedata", "flags.tsv")
    names = None
    if os.path.isfile(catalog):
        with open(catalog, encoding="utf-8", errors="replace") as f:
            names = {line.split("\t")[1] for line in f if "\t" in line}
    check(names)
    text = render()
    if out:
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"{sum(len(c['steps']) for c in CHAINS)} etapes, {len(step_flags())} drapeaux -> {out}")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
