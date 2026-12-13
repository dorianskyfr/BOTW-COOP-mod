"""Régression de la fenêtre de départ observée dans rdn7."""
import contextlib
import io
import unittest
from unittest.mock import patch

import escort_yunobo as escort


class EscortTests(unittest.TestCase):
    def test_walk_requires_explicit_finite_points(self):
        for args in [[], ["--go", "nan", "1"], ["--go", "1", "inf"]]:
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    escort.parse_args(["rdn7", "2", "--walk-only", *args])

    def test_walk_without_patrol(self):
        from types import SimpleNamespace
        for stuck in [False, True]:
            with self.subTest(stuck=stuck), patch.object(escort, "Pilot") as pilot, patch.object(
                escort.Path, "read_text", return_value="{}"
            ), patch("sys.argv", ["escort", "rdn7", "2", "--walk-only", "--go", "20", "0"]), patch.object(
                escort.Sample, "parse"
            ) as parse, patch.object(escort, "move_stick", return_value=(0, 1)), patch.object(
                escort.time, "monotonic", side_effect=range(200)
            ), patch.object(escort.time, "sleep"):
                pad = pilot.return_value
                pad.read_ruta.return_value = [(0, "sample")]
                parse.side_effect = [SimpleNamespace(us=i, enemies=[], player=(0 if stuck or not i else 20, 0, 0))
                                     for i in range(5)]
                self.assertEqual(escort.main(), 1 if stuck else None)
                self.assertEqual(pad.target, 2)
                self.assertTrue(any(c.kwargs.get("ly") for c in pad.pad.call_args_list))
                self.assertTrue(all(c.args[0] == 0 for c in pad.pad.call_args_list))
                pad.pad.assert_called_with(0, ms=100)
                pad.sock.close.assert_called_once()

    def test_first_patrol(self):
        args = escort.parse_args(["rdn7", "1"])
        self.assertEqual(args.hide, (2353.6, -2332.1))
        self.assertEqual(args.go[2:6], [2373.0, -2316.7, 2380.0, -2305.0])
        self.assertTrue(escort.departing(0.9, 1.6, args))
        self.assertFalse(escort.departing(1.7, 1.6, args))
        self.assertFalse(escort.departing(1.59, 1.6, args))
        self.assertFalse(escort.departing(19, 20.1, args))
        self.assertFalse(escort.departing(None, 1.6, args))

    def test_custom_rail_does_not_change_default(self):
        args = escort.parse_args(["rdn7", "1", "--rail", "3", "7", "3", "-5"])
        self.assertEqual(escort.along((6, 2), args.a, args.b), 5)
        self.assertEqual(escort.along((2336.5, -2347.5)), 0)

    def test_dry_run_never_sends_input(self):
        with patch.object(escort, "Pilot") as pilot, patch.object(
            escort.Path, "read_text", return_value="{}"
        ), patch("sys.argv", ["escort", "rdn7", "1", "--dry", "--duration", "0"]):
            escort.main()
        pilot.return_value.pad.assert_not_called()
        pilot.return_value.sock.close.assert_called_once()

    def test_bad_arguments_rejected_before_connection(self):
        for params in [["--rail", "0", "0", "0", "0"], ["--leave", "20"],
                       ["--go", "1", "2", "3"], ["--rail", "0", "0", "1", "0"]]:
            with self.subTest(params=params), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    escort.parse_args(["rdn7", "1"] + params)


if __name__ == "__main__":
    unittest.main()
