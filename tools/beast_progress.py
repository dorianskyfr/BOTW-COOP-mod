"""Compare deux points de sauvegarde sans écriture. Une concordance ne prouve pas le parcours.

python tools/beast_progress.py ruta J1/game_data.sav J2/game_data.sav
Ajouter --after-clear pour contrôler la libération, le don, le réceptacle et la sacoche.
Les HashId viennent des cinq FldObj_Terminal_A_01 reliés à un LinkTagAnd
dans docs/BETES_TERMINAUX.md. Le socle d'entrée est exclu.
"""
import argparse
from dataclasses import dataclass
from pathlib import Path

from save_flags import crc, porch, read_pairs, values


BEASTS = {
    "ruta": ("Water", "Zora", 3732591143, (2418182701, 1474232055, 3878009531, 969080608, 2841367266)),
    "medoh": ("Wind", "Rito", 2498109624, (260772032, 346006798, 646222239, 2384676482, 3082533551)),
    "rudania": ("Fire", "Goron", 3698093779, (114051416, 830334165, 2019624366, 2028699826, 2189178038)),
    "naboris": ("Electric", "Gerudo", 951123958, (1283068278, 1285400923, 1770834567, 2032252909, 2536494785)),
}

# Obj_HeartUtuwa_A_01 de chaque carte Remains*, puis événement de don (flags.cpp).
REWARDS = {"ruta": (3046120871, 122), "medoh": (2805247992, 119),
           "rudania": (2224435968, 116), "naboris": (3159171529, 125)}


@dataclass(frozen=True)
class Progress:
    stand: int
    app: int
    active: tuple
    remaining: int
    access: int
    clear: int
    power: int

    def issues(self):
        issues = []
        if self.stand and not self.app and not self.clear:
            issues.append("socle utilisé sans carte")
        if self.remaining != 5 - len(self.active):
            issues.append("compteur incompatible avec les terminaux actifs")
        if self.access != (len(self.active) == 5):
            issues.append("accès à l'unité centrale incohérent")
        return issues


def inspect(beast, pairs):
    element, people, stand, terminals = BEASTS[beast]
    wanted = {f"MainFieldDungeon_FldObj_Terminal_A_01_{t}": t for t in terminals}
    fields = [f"MainFieldDungeon_FldObj_DownloadTerminal_A_01_{stand}", f"IsGet_App_{element}Relic",
              f"Counter_Terminal{element}", f"Access_AllTerminal{element}", f"Clear_Remains{element}",
              f"IsGet_Obj_HeroSoul_{people}", *wanted]
    by_crc = {crc(name): name for name in fields}
    saved = {}
    for key, value in pairs:
        if key in by_crc:
            name = by_crc[key]
            if name in saved or not 0 <= value <= (5 if name.startswith("Counter_") else 1):
                raise ValueError(f"{name} répété ou hors limites")
            saved[name] = value
    missing = set(fields) - saved.keys()
    if missing:
        raise ValueError("champs absents " + ", ".join(sorted(missing)))
    stand_used, app, count, access, clear, power = (saved[name] for name in fields[:6])
    return Progress(stand_used, app, tuple(t for name, t in wanted.items() if saved[name]),
                    count, access, clear, power)


def compare(first, second):
    differences = []
    if first.active != second.active:
        differences.append("terminaux actifs différents")
    if first.remaining != second.remaining or first.access != second.access:
        differences.append("compteurs ou accès différents")
    return differences


def completion_issues(beast, state, pairs, items):
    """Critères de l'essai avec réceptacle. Aucun jugement sur une partie encore en cours."""
    heart, demo = REWARDS[beast]
    key = f"Obj_HeroSoul_{BEASTS[beast][1]}"
    issues = []
    if not (state.stand and state.app and state.clear and state.power and state.access
            and state.remaining == 0 and state.active == BEASTS[beast][3]):
        issues.append("carte, terminaux, libération ou don incomplets")
    for flag in (f"MainFieldDungeon_Obj_HeartUtuwa_A_01_{heart}", f"IsPlayed_Demo{demo}_0"):
        if values(pairs, crc(flag)) != [1]:
            issues.append(f"{flag} absent, inactif ou répété")
    if [quantity for name, quantity in items if name == key] != [1]:
        issues.append(f"{key} absent ou quantité différente d'un exemplaire")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("beast", choices=BEASTS)
    parser.add_argument("saves", type=Path, nargs=2, metavar="game_data.sav")
    parser.add_argument("--after-clear", action="store_true", help="exiger les récompenses individuelles")
    args = parser.parse_args()
    reports = []
    issues = []
    for player, path in enumerate(args.saves, 1):
        try:
            pairs = read_pairs(path)
            state = inspect(args.beast, pairs)
        except (OSError, ValueError) as exc:
            parser.error(f"J{player} {exc}")
        reports.append(state)
        issues.extend(f"J{player} {issue}" for issue in state.issues())
        if args.after_clear:
            missing = completion_issues(args.beast, state, pairs, porch(pairs))
            issues.extend(f"J{player} {issue}" for issue in missing)
            if not missing:
                print(f"J{player} réceptacle et don confirmés, un exemplaire de Obj_HeroSoul_{BEASTS[args.beast][1]}")
        print(f"J{player} socle={state.stand} carte={state.app} restants={state.remaining} "
              f"actifs={state.active} accès={state.access} libération={state.clear} pouvoir={state.power}")
    issues.extend(compare(*reports))
    for issue in issues:
        print(issue)
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
