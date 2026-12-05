"""Régressions du suivi visuel, sans émulateur ni manette."""

import unittest

import numpy as np

from aim import TargetTrack, blobs, mask_for


class AimTests(unittest.TestCase):
    def test_projectile_mask_keeps_a_thin_blue_blob(self):
        frame = np.zeros((128, 128, 3), dtype=np.uint8)
        frame[48:52, 48:72] = [115, 145, 245]
        frame[80:90, 80:90] = [220, 230, 245]
        self.assertEqual(list(blobs(mask_for(frame, "blue"))), [(60.0, 52.0, 3)])
        frame[29:30, 52:64] = [115, 145, 245]
        self.assertIn((58.0, 30.0, 3), list(blobs(mask_for(frame, "blue"), cell=4)))

    def test_track_follows_motion_instead_of_switching_to_larger_blob(self):
        track = TargetTrack()
        self.assertEqual(track.update([(310, 170, 3)], 1.0, 0.1, (320, 180)), (310, 170))
        x, y = track.update([(320, 172, 3), (440, 220, 40)], 1.1, 0.1, (320, 180))
        self.assertGreater(x, 320)
        self.assertLess(x, 325)
        self.assertGreater(y, 172)
        self.assertEqual(track.observations, 2)

    def test_lost_target_starts_a_new_track_after_a_gap(self):
        track = TargetTrack()
        track.update([(310, 170, 3)], 1.0, 0.1, (320, 180))
        self.assertIsNone(track.update([(500, 300, 30)], 1.1, 0.1, (320, 180)))
        self.assertEqual(track.update([(500, 300, 30)], 1.5, 0.1, (320, 180)), (500, 300))
        self.assertEqual(track.observations, 1)


if __name__ == "__main__":
    unittest.main()
