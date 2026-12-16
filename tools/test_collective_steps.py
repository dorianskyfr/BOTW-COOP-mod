"""Tests des etapes collectives (tools/collective_steps.py) : table coherente, include a jour, et
objets de carte qui en dependent rendus partageables par l'audit des objets de quete."""
import os
import sys
import unittest

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
import collective_steps as cs  # noqa: E402

INC = os.path.join(TOOLS, "..", "plugin", "overlay", "source", "program", "collective_steps.inc")


class CollectiveSteps(unittest.TestCase):
    def test_table_is_consistent(self):
        cs.check()

    def test_include_is_current(self):
        with open(INC, encoding="utf-8") as f:
            self.assertEqual(f.read(), cs.render(), "collective_steps.inc perime : relancer tools/collective_steps.py")

    def test_rudania_order_and_clears(self):
        chain = cs.CHAINS[0]
        triggers = [t for _, t, _, _ in chain["steps"]]
        self.assertEqual(triggers, ["Fire_Relic_Bridge", "Fire_Relic_Battle1stAttack",
                                    "Fire_Relic_Battle2ndAttack", "Fire_Relic_Battle3rdAttack"])
        # Le canon tire n'est plus pret, Yunobo cesse de suivre apres le canon 3.
        last = chain["steps"][-1]
        self.assertIn("Fire_Relic_DeathMT_Cannon3", last[3])
        self.assertIn("Fire_Relic_NPC020_Follow", last[3])
        # L'entree reste au joueur qui entre (scene de Daruk).
        for _, _, sets, _ in chain["steps"]:
            for own in ("Enter_RemainsFire", "FirstMessage_RemainsFire", "IsPlayed_Demo705_0"):
                self.assertNotIn(own, sets)

    def test_medoh_batteries_in_any_order(self):
        medoh = next(c for c in cs.CHAINS if c["name"] == "Medoh")
        after = {label: req for label, _, _, _, req in cs.steps_of(medoh)}
        self.assertIsNone(after["epreuve de Teba"])
        for battery in ("batterie avant", "batterie gauche", "batterie droite", "batterie arriere", "combat gagne"):
            self.assertEqual(after[battery], "epreuve de Teba")
        # La derniere etape ouvre l'entree commune.
        self.assertEqual(medoh["steps"][-1][1], "Wind_Relic_BattleClear")

    def test_audit_counts_step_flags_as_shared(self):
        import audit_quest_objects as aq
        rows = [{"name": n, "type": "bool_data", "IsSave": "True"}
                for n in ("Fire_Relic_Demo346_4", "IsPlayed_Demo114_0", "Fire_Relic_DroneONOFF_Demo346_4")]
        unshared = aq.build_rules(rows)
        self.assertFalse(unshared("Fire_Relic_Demo346_4"))
        self.assertFalse(unshared("IsPlayed_Demo114_0"))
        self.assertTrue(unshared("Fire_Relic_DroneONOFF_Demo346_4"))


if __name__ == "__main__":
    unittest.main()
