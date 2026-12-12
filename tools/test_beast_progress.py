import unittest

import beast_progress as bp
from save_flags import crc


class BeastProgress(unittest.TestCase):
    def setUp(self):
        # J1 après deux terminaux. L'identifiant de l'entrée n'est pas un sixième terminal.
        self.flags = {
            0xe14b2e39: 1, 0x75253bb4: 1, 0xce303243: 3, 0xbe0cd665: 0,
            0xb742dd6c: 0, 0x0d61d7d4: 0, 0x1cc64a4e: 0, 0x15da6f8c: 1,
            0x7133d21a: 1, 0x41ac752f: 0, 0xba2edb7f: 0,
            crc("MainFieldDungeon_FldObj_Terminal_A_01_3439469688"): 1,
        }

    def report(self, flags):
        return bp.inspect("ruta", list(flags.items()))

    def test_counts_only_the_five_terminals(self):
        state = self.report(self.flags)
        self.assertEqual(state.active, (2418182701, 1474232055))
        self.assertEqual(state.remaining, 3)
        self.assertEqual(state.issues(), [])

    def test_checks_different_terminals_even_with_equal_counters(self):
        other = self.flags.copy()
        other[0x15da6f8c], other[0xba2edb7f] = 0, 1
        self.assertTrue(bp.compare(self.report(self.flags), self.report(other)))

    def test_personal_map_is_allowed_but_a_consumed_stand_without_an_app_is_not(self):
        other = self.flags.copy()
        other[0x75253bb4] = 0
        self.assertTrue(self.report(other).issues())
        other[0xe14b2e39] = 0
        self.assertFalse(bp.compare(self.report(self.flags), self.report(other)))

    def test_forced_counter_or_access_cannot_hide_missing_activations(self):
        self.flags[0xce303243] = 0
        self.flags[0xbe0cd665] = 1
        self.assertGreaterEqual(len(self.report(self.flags).issues()), 2)

    def test_unknown_or_ambiguous_values_never_default_to_zero(self):
        for extra in ([], [(0xb742dd6c, 1), (0xb742dd6c, 1)], [(0xb742dd6c, 2)]):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                bp.inspect("ruta", [(k, v) for k, v in self.flags.items() if k != 0xb742dd6c] + extra)
