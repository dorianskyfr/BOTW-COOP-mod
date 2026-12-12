"""Relecture de la variante utilisée par l'invité de rrw11. Sans émulateur ni sauvegarde."""
import hashlib
from pathlib import Path
import struct
import tempfile
import unittest

import build_ruta_return as zora


class Route(unittest.TestCase):
    def test_variant_changes_only_the_counted_actor_keys(self):
        data = b"prefix" + b"\x08\x00Prince03\x00" * 71 + b"suffix"
        result = zora.bind_guest(data)
        self.assertEqual(result, data.replace(b"Prince03", b"Prince01"))
        self.assertEqual(len(result), len(data))
        for bad in (data[:-9], result, data + b"Prince03", data + b"\x08\x00Prince03\x00", data + b"Prince01"):
            with self.assertRaises(ValueError):
                zora.bind_guest(bad)

    def test_reject_incompatible_source_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / zora.FILE
            src.parent.mkdir()
            src.write_bytes(b"autre mise a jour")
            target = Path(tmp) / "sortie"
            with self.assertRaises(ValueError):
                zora.generate(Path(tmp), target)
            self.assertFalse(target.exists())

    def test_one_graph_with_native_budget_and_alignment(self):
        romfs = Path(__file__).resolve().parents[1] / "build" / "romfs-1.9.0"
        if not (romfs / zora.FILE).is_file():
            self.skipTest("scène personnelle non extraite")
        import evfl
        import oead
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            zora.generate(romfs, target)
            self.assertFalse((target / zora.FILE).exists(), "ne doit pas remplacer la scène d'origine")
            self.assertEqual([p.name for p in target.iterdir()], ["botw-coop-ruta.sbeventpack"])
            result = target / "botw-coop-ruta.sbeventpack"
            data = result.read_bytes()
            with self.assertRaises(FileExistsError):
                zora.generate(romfs, target)
            self.assertEqual(result.read_bytes(), data)
        raw = bytes(oead.yaz0.decompress(data))
        self.assertEqual(len(raw), 540264)
        base, = struct.unpack_from("<I", raw, 12)
        count, = struct.unpack_from("<H", raw, 26)
        for i in range(count):
            offset, = struct.unpack_from("<I", raw, 40 + i * 16)
            self.assertEqual((base + offset) % 256, 0)
        output = oead.Sarc(raw)
        original = oead.Sarc(oead.yaz0.decompress((romfs / zora.FILE).read_bytes()))
        self.assertEqual(count, original.get_num_files())
        for item in original.get_files():
            if item.name != zora.FLOW:
                self.assertEqual(bytes(output.get_file(item.name).data), bytes(item.data))
        old = bytes(original.get_file(zora.FLOW).data)
        new = bytes(output.get_file(zora.FLOW).data)
        self.assertLessEqual(len(new), len(old))
        before, after = evfl.EventFlow(), evfl.EventFlow()
        before.read(old)
        after.read(new)
        self.assertEqual(before.name, after.name)
        self.assertEqual([e.name for e in before.flowchart.entry_points],
                         [e.name for e in after.flowchart.entry_points])
        changes = []
        for a, b in zip(before.flowchart.events, after.flowchart.events, strict=True):
            self.assertEqual(type(a.data), type(b.data))
            if isinstance(a.data, evfl.ActionEvent):
                if str(a.data.actor_action.v) != str(b.data.actor_action.v):
                    changes.append((str(a.data.actor_action.v), str(b.data.actor_action.v)))
                    self.assertEqual(a.data.params.data["AnchorUniqueName"], "PrinceHandshake")
                    self.assertEqual(str(b.data.actor.v.identifier), "Npc_ZoraB001[Prince01]")
                    self.assertTrue(b.data.params.data["IsWaitFinish"])
                if str(a.data.actor_action.v) in ("Demo_AdvanceQuest", "Demo_FlagON", "Demo_FlagOFF"):
                    self.assertEqual(a.data.params.data, b.data.params.data)
        self.assertEqual(changes, [("Demo_MoveToAnchor", "Demo_WarpToActor")])
        # Empreinte de la ressource décompressée qui a franchi la poignée de main.
        self.assertEqual(hashlib.sha256(raw).hexdigest(), "1b8de8dbdd645946a42c57876776657b051f2ca7e4ddfaf0b6ba03c148fd7f8b")
