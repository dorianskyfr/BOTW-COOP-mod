import tempfile
import unittest
from pathlib import Path

from drive import final_rotation


class RotationConfirmation(unittest.TestCase):
    def test_partial_angle_and_old_confirmation_are_not_a_success(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "game.txt"
            self.assertIsNone(final_rotation(path, 0))
            line = b"[botw-coop] rotation : angle final envoye 79030d33 -150.00 -> -150.00 degres\r\n"
            offset = path.write_bytes(line)
            for record in [b"", line.replace(b"final ", b""), line.replace(b"79030d33", b"deadbeef"),
                           line[:-2], line.replace(b"envoye", b"rejoint")]:
                path.write_bytes(line + record)
                self.assertIsNone(final_rotation(path, offset))
            path.write_bytes(line + b"unrelated\n" + line)
            self.assertIn("-150.00", final_rotation(path, offset))

    def test_a_new_motion_invalidates_the_previous_destination(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "game.txt"
            path.write_text("rotation : angle final envoye 79030d33 -125.00 -> -125.00 degres\n"
                            "rotation : angle envoye 79030d33 -126.00 -> -126.00 degres\n")
            self.assertIsNone(final_rotation(path, 0))
