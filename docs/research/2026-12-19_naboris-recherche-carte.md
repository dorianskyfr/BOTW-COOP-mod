> Rapport d'un sous-agent (OpenRouter Nemotron, lecture seule), relu le 2026-12-19 : positions, HashId et noms de drapeaux vérifiés dans `RemainsElectric.pack` et `build/gamedata/flags.tsv`. La chaîne proposée (§4) est une hypothèse : déclencheurs et ordre non vérifiés en jeu.

# Vah Naboris Collective Chain - Research Report

## 1. Acteurs depuis RemainsElectric.pack

**Terminaux** (FldObj_Terminal_A_01 / DgnObj_RemainsTerminalBody_A) - 4 positions:
- (0.0, 98.2, 132.5) Hash 827907445
- (-15.0, 133.9, 0.0) Hash 3489382707
- (12.0, 105.0, -25.0) Hash 3747003481
- (0.0, 154.7, 37.0) Hash 3926727362

**Pierre de guidage** (FldObj_DownloadTerminal_A_01):
- (0.0, 99.9, -48.0) Hash 951123958

**Acteurs de rotation** (DungeonRotateTag* etSoundProxy):
- DungeonRotateTagRemainsElec: (0.0, 105.0, 25.0) Hash 1268885355, (0.0, 105.0, -25.0) Hash 3415795705
- DungeonRotateTagShuttle: (0.0, 111.0, 71.5) Hash 654914109, (0.0, 172.0, 78.0) Hash 2037256998
- Tambours/ SoundProxy: 7 sound proxies with rotate tags

**Yeux de Malice** (TwnObj_GanonGrudgeSolid_Eyeball_A_01):
- 7 instances across the arena, e.g. (7.5, 82.0, 47.5) Hash 477411398, (-16.0, 133.0, 39.0) Hash 493726876, etc.

**Autres**: DgnObj_SwitchElectricity_A_01 (électricité), DgnObj_IbutsuElectric* (lifts), FldObj_Terminal_A_01 (terminals), Enemy_Guardian_Mini_Junior_Dark

## 2. Drapeaux flags.tsv - Electric_Relic_*

**Ready/Activated chain** (ResetType 0):
- Electric_Relic_Ready (c96380d8) - entry trigger
- Electric_Relic_Activated (55c43d86) - activated state
- Electric_Relic_Finished (de587664) - completion
- Electric_Relic_GetBack (7bba3eae) - retrieval
- Electric_Relic_Deliver (46a96afc) - delivery

**Battle/State** (ResetType 2):
- Electric_Relic_Battle (dd1905ae) - ResetType 2
- Electric_Relic_PosReset (1653b796) - ResetType 2

**Others** (ResetType 0): FirstTalk, Invasion, AssassinBoss, AssassinFirst, Defeat, RunningStop, SunazarashiRouge, ThrownOut, BomArrowGet, Search, Arrival, Varetta_first, Varetta_first_lady, BomArrowGet2, BomArrowGet3

## 3. Drapeaux flags.tsv - RemainsElectric*

**Entry/Clear** (ResetType 0):
- Enter_RemainsElectric (eb2a1ff7) - entry flag
- Active_RemainsElectric (dec8c8e7) - active state
- Clear_RemainsElectric (18d100e9) - cleared
- FirstMessage_RemainsElectric (580d4235) - first message

**Rotation/Drums** (ResetType 0):
- RemainsElectric_FirstRotateCap (8d57be26)
- RemainsElectric_FirstRotateDrum1 (d914715d), Drum2 (401d20e7), Drum3 (371a1071)
- RemainsElectric_FirstRotateNeck (4e6eb48d), Tail (1248d683)
- RemainsElectric_FirstRotateDrum (cd41f1fe)

**Drum states** (ResetType 2 - persistent):
- RemainsElectric_Drum1Rotate0 (9cfbb6b2), Drum2Rotate0 (1274b151), Drum3Rotate0 (dedeb1cf)

**Keys/SmallKey**: RemainsElectric_SmallKey00-09 (ResetType 0)

**Progress** (ResetType 0): RemainsElectric_1st (96967500), RemainsElectric_2nd (760bb721), RemainsElectric_NeckCapstanArea (d516140c), RemainsElectric_NeckSWitchOn (e2894e86)

## 4. Chaîne collective proposée pour Naboris

```
CHAINS = [
    {
        "name": "Naboris",
        "requires": "Electric_Relic_Ready",
        "stage": "MainFieldDungeon/RemainsElectric",
        "entered": "Enter_RemainsElectric",
        "entry_event": ("Demo706_0", "EnterRemainElectric"),
        "entry_played": "IsPlayed_Demo706_0",
        "steps": [
            ("entree", "Enter_RemainsElectric", [], [], None),
            ("activation", "Electric_Relic_Activated", ["Electric_Relic_Ready"], [], "entree"),
            ("premiere_rotation", "RemainsElectric_FirstRotateDrum1", ["RemainsElectric_FirstRotateCap"], [], "activation"),
            ("deuxieme_rotation", "RemainsElectric_FirstRotateDrum2", ["RemainsElectric_FirstRotateCap"], [], "premiere_rotation"),
            ("troisieme_rotation", "RemainsElectric_FirstRotateDrum3", ["RemainsElectric_FirstRotateCap"], [], "deuxieme_rotation"),
            ("rotation_corps", "RemainsElectric_FirstRotateNeck", ["RemainsElectric_FirstRotateNeck"], [], "troisieme_rotation"),
            ("rotation_queue", "RemainsElectric_FirstRotateTail", ["RemainsElectric_FirstRotateNeck"], [], "rotation_corps"),
            ("bataille", "Electric_Relic_Battle", [], ["Electric_Relic_PosReset"], "rotation_queue"),
            ("fin", "Clear_RemainsElectric", [], [], "bataille"),
        ],
    },
]
```

## 5. Incertitudes

- **Entry event**: Demo706_0/EnterRemainElectric non validé dans le jeu; la valeur peut différer de Fire_Relic/Demo705_0 used par Rudania
- **Step mapping**: L'ordre des 4 drums de Naboris (vs 3 canons Rudania/4 batteries Medoh) n'est pas certain depuis les données disponibles
- **ResetType**: Electric_Relic_Battle et les drumstates ont ResetType 2 (ne sont pas recopiés par défaut); la chaîne peut ne pas couvrir ces drapeaux
- **Acteurs non cartographiés**: Certaines positions de terminals/rotations n'ont pas de drapeau dédié dans flags.tsv
- **Points faibles Ganon**: Les Enemy_*Ganon* ou yeux de Malice n'ont pas de drapeau Electric_Relic dédié visible

**Commandes exécutées**:
- `python -I tools/list_pack_map.py build\romfs-1.9.0\Pack\RemainsElectric.pack` - extraction acteurs positions HashId
- `grep Electric_Relic flags.tsv` - liste drapeaux Electric
- `grep RemainsElectric flags.tsv` - liste drapeaux RemainsElectric