import math
import unittest
from dataclasses import replace

from puzzle_aim import gate_open, moment, predict_terminal, stick, matches_prompt, stasis_target, aligned_ball, trunk_tip
from ruta_aim import Actor, Sample


def frame(us, y, z, **updates):
    a = Actor("T", 0xe725babb, (0.5, y, z))
    sample = Sample(us, 4, -1, -1, 0, False, (4, 45.33, 7), 1.0, 1.78,
                    (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0), (a,))
    return replace(sample, **updates)


class PuzzleAim(unittest.TestCase):
    def test_terminal_up_is_at_the_top(self):
        self.assertAlmostEqual(moment(frame(2, 45.5, 6.5)).angle, 0.0)
        self.assertAlmostEqual(abs(moment(frame(2, 39.5, 6.5)).angle), math.pi)
        self.assertIsNone(moment(frame(2, 42.5, 6.5)))
        self.assertIsNone(moment(frame(2, 45.5, 6.5, actors=())))

    def test_predicts_short_arc_across_pi_and_rejects_stale_frames(self):
        a = frame(100000, 39.5, 6.53)
        b = frame(200000, 39.5, 6.47)
        self.assertAlmostEqual(predict_terminal(a, b, 0.1)[2], 6.41, places=2)
        for invalid in [replace(a, visit=2), replace(a, us=-1000000), replace(a, us=b.us),
                        replace(a, actors=()), replace(a, busy=True)]:
            self.assertIsNone(predict_terminal(invalid, b, 0.1))

    def test_gate_requires_observed_offset(self):
        s = frame(0, 39.51, 6.78)
        self.assertFalse(gate_open(s))
        gate = Actor("G", 0xf9ff8411, (2, 35.53, 7.15))
        self.assertTrue(gate_open(replace(s, actors=s.actors + (gate,))))
        closed = replace(gate, position=(2, 39.51, 6.78))
        self.assertFalse(gate_open(replace(s, actors=s.actors + (closed,))))

    def test_camera_floor_projection_ignores_pitch_and_translation(self):
        s = frame(1, 45.5, 6.5)
        self.assertEqual(stick(s, (0, 0, -5)), (0, 1))
        self.assertEqual(stick(s, (2, 3, 0)), (1, 0))
        rotated = replace(s, view=(0, 0, -1, 2, -0.6, 0.8, 0, 3, 0.8, 0.6, 0, 1))
        self.assertEqual(stick(rotated, (-3, 6, 0)), (0, 1))
        self.assertIsNone(stick(replace(s, view=()), (1, 2, 3)))

    def test_context_requires_the_label_as_well_as_the_button(self):
        import numpy as np
        ref = np.zeros((40, 120), dtype=np.uint8)
        ref[5:35, 3:31] = 220
        ref[10:30, 43:97:3] = 210
        self.assertTrue(matches_prompt(ref, ref))
        no_label = ref.copy()
        no_label[:, 35:] = 0
        self.assertFalse(matches_prompt(no_label, ref))
        no_button = ref.copy()
        no_button[:, :35] = 0
        self.assertFalse(matches_prompt(no_button, ref))

    def test_reverse_wheel_requires_real_ball_gate_and_rune(self):
        def capture(us, deg):
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            a = frame(us, 42.5 + 3*c, 6.5 + 3*s, cryonis=(1, 0, -1, 0))
            return replace(a, actors=a.actors + (Actor("G", 0xf9ff8411, (2, 42.5 + 7*c, 6.5 + 7*s)),
                                                  Actor("O", 0xf361a91b, (0, 43.3, 10))))
        prev, cur = capture(100000, -57.8), capture(200000, -56.9)
        self.assertAlmostEqual(stasis_target(prev, cur)[1], 43.6)
        self.assertIsNone(stasis_target(cur, capture(300000, -57.8)))
        for wrong in [replace(cur, visit=0), replace(cur, busy=True), replace(cur, actors=cur.actors[:-1]),
                      replace(cur, actors=cur.actors[::2]), replace(cur, cryonis=(1, 1, 2, 0)),
                      replace(cur, player=(37, 45, 7))]:
            self.assertIsNone(stasis_target(prev, wrong))

    def test_highlight_distinguishes_yellow_from_selected_green(self):
        import numpy as np
        a = np.zeros((810, 1280, 3), dtype=np.uint8)
        a[350:410, 600:682] = (255, 215, 15)
        self.assertFalse(aligned_ball(a))
        a[350:410, 600:682] = (197, 250, 113)
        self.assertTrue(aligned_ball(a))
        self.assertFalse(aligned_ball(a[:400]))

    def test_tip_matches_observed_crank_positions(self):
        self.assertEqual(trunk_tip(0), (0, 9.7, 209.263657))
        _, y, z = trunk_tip(-125)
        self.assertAlmostEqual(y, 150.33, delta=.02)
        self.assertAlmostEqual(z, 93.94, delta=.02)
