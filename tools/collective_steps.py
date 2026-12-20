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
  - l'etape qu'elle requiert (par defaut la precedente de la chaine ; None : aucune) : recevoir une etape
    applique aussi celles qu'elle requiert, de proche en proche (batteries de Medoh dans n'importe quel ordre).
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
    # Medoh (Wind_Relic), d'apres medoh-apres-saki -> medoh-entree-apres-canons (J1, 12 decembre 2026) et le
    # flux Demo348_0 (fin du combat : Battery_A_02_Die_*, Demo117_0, puis scene vers RemainsWind StartDemoEnter).
    # Les quatre batteries tombent dans n'importe quel ordre : chacune ne demande que l'epreuve de Teba.
    {
        "name": "Medoh",
        "requires": "Wind_Relic_Activated",
        "stage": "MainFieldDungeon/RemainsWind",
        "entered": "Enter_RemainsWind",
        "entry_event": ("Demo704_0", "EnterRemainWind"),
        "entry_played": "IsPlayed_Demo704_0",
        "steps": [
            ("epreuve de Teba", "Wind_Relic_ParashawlClear", [
                "Wind_Relic_Parashawl", "Wind_Relic_ParashawlFinished", "Wind_Relic_ParashawlPlaying",
                "Wind_Relic_Step1", "Wind_Relic_NPC010_First", "Wind_Relic_NPC010_Parashowl_First",
                "Wind_Relic_BombArrow2", "Rito_NPC010_First_Parashawl",
            ], [], None),
            ("batterie avant", "Wind_Relic_Battery_A_02_Die_Front", [], [], "epreuve de Teba"),
            ("batterie gauche", "Wind_Relic_Battery_A_02_Die_L", [], [], "epreuve de Teba"),
            ("batterie droite", "Wind_Relic_Battery_A_02_Die_R", [], [], "epreuve de Teba"),
            ("batterie arriere", "Wind_Relic_Battery_A_02_Die_Rear", [], [], "epreuve de Teba"),
            ("combat gagne", "Wind_Relic_BattleClear", [
                "Wind_Relic_Battle", "Wind_Relic_BattleFinished", "Wind_Relic_BattlePlaying",
                "Wind_Relic_NPC010_Battle_First", "Wind_Relic_Battery_A_02_Die_Front", "Wind_Relic_Battery_A_02_Die_L",
                "Wind_Relic_Battery_A_02_Die_R", "Wind_Relic_Battery_A_02_Die_Rear", "IsPlayed_Demo348_0",
                "IsPlayed_Demo117_0",
            ], ["Wind_Relic_NPC10_HelpYou"], "epreuve de Teba"),
        ],
    },
    # Naboris (Electric_Relic), d'apres naboris-kohga-renfort2 (debut du combat, J1) -> sauvegarde apres le coffre
    # du Casque de la foudre (nab11, 20 decembre 2026 : Kohga battu a la main par Dorian sur J1, coffre ouvert).
    # Le debut du combat (nab3 : Electric_Relic_AssassinFirst, AssassinBoss_Create, IsPlayed_Demo347_0) est repris
    # pour que le destinataire ne retrouve pas Kohga. Location_Assassin (decouverte du lieu) reste individuel.
    # L'objet du casque (Obj_Armor_115_Head) n'est pas copie : seul le drapeau IsGet l'est.
    {
        "name": "Naboris",
        "requires": "Electric_Relic_Activated",
        "stage": "MainFieldDungeon/RemainsElectric",
        "entered": "Enter_RemainsElectric",
        "entry_event": ("Demo706_0", "EnterRemainElectric"),
        "entry_played": "IsPlayed_Demo706_0",
        "steps": [
            ("casque recupere", "Electric_Relic_GetBack", [
                "Electric_Relic_AssassinFirst", "AssassinBoss_Create", "IsPlayed_Demo347_0", "IsPlayed_Demo347_1",
                "AssassinBoss_TreasureBoxCreate", "MainField_TBox_Field_Stone_NoReaction_854114284",
                "MainField_Enemy_Assassin_Senior_2126854204", "IsGet_Obj_Armor_115_Head",
            ], [], None),
            # Remise a Riju (Demo347_6, avance la quete a Strategy, souvenir d'Urbosa Demo153), d'apres naboris-retour-riju
            # -> sauvegarde de J2 apres la scene (nab13) : J2 l'a jouee sans l'objet, grace a l'etape precedente.
            ("casque remis a Riju", "Electric_Relic_Deliver", [
                "IsPlayed_Demo347_6", "Electlic_Relic_raimeinokabuto", "Demo347_2RougeGenFlg", "RemainsElectric_2nd",
                "IsPlayed_Demo153_0",
            ], ["RemainsElectric_1st"]),
            # Assaut exterieur gagne (Demo347_3), d'apres naboris-poste-de-guet -> sauvegarde de J1 dans la Creature
            # (nab16 : strategie de Riju au poste de guet, combat a dos de phoque joue a la main par Dorian). L'etat
            # transitoire du combat (Electric_Relic_Battle, SunazarashiRouge) n'est pas propage : seul l'etat apres
            # la victoire l'est, et le destinataire entre ensuite par l'entree commune (Demo706_0). Les fleches
            # bombes donnees par Riju (Electric_Relic_BomArrowGet) restent dans la poche de celui qui a combattu.
            ("assaut exterieur gagne", "Electric_Relic_Invasion", [
                "Electric_Relic_Strategy", "Electlic_Relic_Rush", "Electlic_Relic_Sunazarashi",
                "Electric_Relic_BomArrowGet", "IsPlayed_Demo347_2", "IsPlayed_Demo709_0", "IsPlayed_Demo721_0",
                "IsPlayed_Demo347_3", "IsPlayed_Demo123_0",
            ], ["Demo347_2RougeGenFlg", "Electric_Relic_Battle", "Electric_Relic_SunazarashiRouge",
                "Electlic_Relic_Demo347_2"]),
        ],
    },
]

PREVIOUS = object()  # etape precedente de la chaine (defaut)

# Objet remis par l'etape (declencheur -> objet de la poche) : la scene du jeu le retire chez celui qui agit
# (Demo347_6 : Demo_IncreasePorchItem Obj_Armor_115_Head -1). Le destinataire qui en garde un exemplaire le perd
# aussi a la reception de l'etape (un seul retrait, rien si absent) : pas de casque en double apres la remise.
STEP_HANDED_ITEMS = {
    "Electric_Relic_Deliver": "Obj_Armor_115_Head",
}


def steps_of(chain):
    """(libelle, declencheur, poses, remises a zero, libelle de l'etape requise ou None)."""
    previous = None
    for step in chain["steps"]:
        label, trigger, sets, clears = step[:4]
        after = step[4] if len(step) > 4 else PREVIOUS
        yield label, trigger, sets, clears, previous if after is PREVIOUS else after
        previous = label


def crc(name):
    return zlib.crc32(name.encode()) & 0xFFFFFFFF


def step_flags():
    """Drapeaux rendus coherents entre les joueurs par les etapes (declencheurs et ecritures)."""
    names = set()
    for chain in CHAINS:
        for _, trigger, sets, clears, _ in steps_of(chain):
            names.add(trigger)
            names.update(sets)
            names.update(clears)
    return names


def check(catalog_names=None):
    seen = {}
    for chain in CHAINS:
        labels = []
        for label, trigger, sets, clears, after in steps_of(chain):
            if trigger in sets or trigger in clears or set(sets) & set(clears):
                raise SystemExit(f"{chain['name']} {label} : drapeau a la fois pose et remis a zero")
            if trigger in seen:
                raise SystemExit(f"declencheur en double : {trigger}")
            if after is not None and after not in labels:
                raise SystemExit(f"{chain['name']} {label} : l'etape requise {after!r} doit la preceder")
            seen[trigger] = label
            labels.append(label)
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
        index = {}
        for label, trigger, sets, clears, after in steps_of(chain):
            first = len(writes)
            writes += [(crc(n), 1, n) for n in sets] + [(crc(n), 0, n) for n in clears]
            index[label] = len(steps)
            steps.append((c, f"{chain['name']} {label}", crc(trigger), trigger, first, len(writes) - first,
                          index[after] if after is not None else -1, STEP_HANDED_ITEMS.get(trigger)))
        ev, entry = chain["entry_event"]
        chains.append((chain["name"], crc(chain["requires"]), chain["stage"], crc(chain["entered"]), ev, entry,
                       crc(chain["entry_played"]), first_step, len(steps) - first_step))
    out.append("constexpr CollectiveWrite CollectiveWrites[] = {")
    out += [f"    {{ 0x{h:08x}, {v} }}, /* {n} */" for h, v, n in writes]
    out.append("};")
    out.append("constexpr CollectiveStep CollectiveSteps[] = {")
    out += [f"    {{ {c}, \"{label}\", 0x{h:08x}, {first}, {count}, {after}, "
            f"{'\"' + item + '\"' if item else 'nullptr'} }}, /* {t} */"
            for c, label, h, t, first, count, after, item in steps]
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
