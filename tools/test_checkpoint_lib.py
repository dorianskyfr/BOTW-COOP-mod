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
