"""Entrées locales d'Eden hors relais, sans application Windows pendant les tests."""
import unittest

import eden_keys


class LocalPad(unittest.TestCase):
    def test_reads_real_binding_not_another_player(self):
        config = ['player_1_button_a="engine:keyboard,code:67,toggle:0"',
                  'player_0_button_a="code:86,engine:keyboard,toggle:0"']
        self.assertEqual(eden_keys.binding(config, "A"), 86)

    def test_rejects_missing_or_unsafe_bindings(self):
        for value in ("engine:sdl,code:67", "engine:keyboard,code:67,toggle:1",
                      "engine:keyboard,code:13", "engine:keyboard,code:0", ""):
            with self.subTest(value=value), self.assertRaises(ValueError):
                eden_keys.binding([f'player_0_button_a="{value}"'], "A")

    def test_player_zero_cannot_target_last_window(self):
        for player in (-1, 0, 3):
            with self.subTest(player=player), self.assertRaises(ValueError):
                eden_keys.target_pid([41, 52], player)
        self.assertEqual(eden_keys.target_pid([41, 52], 2), 52)

    def test_only_portable_test_instances(self):
        from pathlib import Path
        root = Path.cwd()
        named = root / "build" / "eden" / "t_ruta" / "eden.exe"
        # Le banc d'un worktree peut être une jonction vers le banc principal.
        self.assertEqual(eden_keys.test_config(root, named), named.parent.resolve() / "user/config/qt-config.ini")
        for exe in (root / "eden.exe", named.with_name("chrome.exe"),
                    root / "build/eden/_modele/eden.exe", root / "build/eden/t_test/sub/eden.exe"):
            with self.subTest(exe=exe), self.assertRaises(ValueError):
                eden_keys.test_config(root, exe)
