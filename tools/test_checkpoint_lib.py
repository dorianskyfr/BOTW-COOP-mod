import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import checkpoint_lib


class PreparedSourceTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.library = root / "checkpoints"
        self.enterContext(mock.patch.multiple(checkpoint_lib, LIB=str(self.library),
                                             MANIFEST=str(self.library / "manifest.json"),
                                             DOC=str(root / "CHECKPOINTS.md")))
        self.enterContext(mock.patch.object(checkpoint_lib, "summary", return_value={
            "map": "MainFieldDungeon/RemainsWater", "pos": [48, 6, 3], "hearts_quarters": 16,
            "max_hearts_quarters": 16, "terminals_left": {"Water": 3}, "gear": [], "food": []}))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.arguments = ["checkpoint_lib.py", "make", "--id", "ruta-equipe", "--title", "Ruta",
                          "--target", "ruta", "--stage", "avant-mecanisme", "--kind", "prepared"]
        for seat in (1, 2):
            slot = root / f"j{seat}" / "coop" / "2"
            slot.mkdir(parents=True)
            (slot / "game_data.sav").write_bytes(bytes([seat]))
            self.arguments.extend((f"--j{seat}", str(slot)))

    def run_make(self, *extra):
        with mock.patch.object(sys, "argv", self.arguments + list(extra)):
            checkpoint_lib.main()

    def test_already_prepared_saves_keep_their_kind_and_bytes(self):
        self.run_make("--prepared-source", "--note", "Sources equipees avant l'essai.")
        point = checkpoint_lib.load_manifest()["checkpoints"]["ruta-equipe"]
        self.assertEqual(point["kind"], "prepared")
        self.assertIn("Sources equipees", point["note"])
        for seat in (1, 2):
            self.assertEqual(point[f"j{seat}"]["sha256"], point[f"j{seat}"]["source_sha256"])
            self.assertEqual(point[f"j{seat}"]["changes"], [])

    def test_prepared_source_requires_provenance_note(self):
        with self.assertRaisesRegex(SystemExit, "note de provenance"):
            self.run_make("--prepared-source")
        self.assertFalse(self.library.exists())


class InventoryReplacementTests(unittest.TestCase):
    def test_bomb_arrows_use_native_key_and_unequip_the_old_stack(self):
        import prepare_test_inventory as pti
        items = [["ElectricArrow", 20, 1], ["AncientArrow", 5, 0], ["Weapon_Shield_003", 2300, 1]]
        pti.insert(items, "BombArrow_A", 40, True)
        self.assertEqual(items, [["ElectricArrow", 20, 0], ["BombArrow_A", 40, 1],
                                 ["AncientArrow", 5, 0], ["Weapon_Shield_003", 2300, 1]])

    def test_legacy_bomb_arrow_request_cannot_write_an_empty_quiver(self):
        import prepare_test_inventory as pti
        items = [["NormalArrow", 30, 1]]
        pti.insert(items, "BombArrow", 1, True)
        pti.insert(items, "BombArrow_A", 9, False)
        self.assertEqual(items, [["NormalArrow", 30, 0], ["BombArrow_A", 10, 1]])

    def test_remove_then_insert_keeps_bow_pouch_within_capacity(self):
        # Point Ganon a l'arc ancien : sacoche de 5 arcs pleine chez J1 (arc 014 + quatre arcs 033).
        import prepare_test_inventory as pti
        items = [["Weapon_Bow_014", 2000, 0], ["Weapon_Bow_033", 2000, 1], ["Weapon_Bow_033", 2000, 0],
                 ["Weapon_Bow_033", 2000, 0], ["Weapon_Bow_033", 2000, 0], ["NormalArrow", 200, 1]]
        self.assertEqual(pti.remove(items, "Weapon_Bow_033"), 4)
        for equip in (True, False, False):
            pti.insert(items, "Weapon_Bow_023", 12000, equip)
        bows = [i for i in items if pti.category(i[0]) == 1]
        self.assertEqual(len(bows), 4)
        self.assertEqual([i[0] for i in bows if i[2]], ["Weapon_Bow_023"])   # un seul arc equipe
        self.assertEqual(pti.remove(items, "Weapon_Bow_999"), 0)
