"""Régression de la fenêtre de départ observée dans rdn7."""
import contextlib
import io
import unittest
from unittest.mock import patch

import escort_yunobo as escort


class EscortTests(unittest.TestCase):
    def test_first_patrol(self):
        args = escort.parse_args(["rdn7", "1"])
        self.assertEqual(args.hide, (2353.6, -2332.1))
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
