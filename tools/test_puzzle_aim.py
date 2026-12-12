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
    def test_crank_camera_rotates_about_the_observed_pivot(self):
        from puzzle_aim import crank_target
        pivot = (1, 0, 0, 0, 0, 1, 0, 84, 0, 0, 1, 86.5)
        position = crank_target(pivot, 5.1, 90)
        self.assertAlmostEqual(position[0], 0)
        self.assertAlmostEqual(position[1], 78.9)
        self.assertEqual(position[2], 86.5)
        vertical = (0, -1, 0, 2, 1, 0, 0, 84, 0, 0, 1, 86.5)
        self.assertAlmostEqual(crank_target(vertical, 5.1, 90)[0], 7.1)
        for bad in ((), (0,) * 12, (math.nan,) + pivot[1:], pivot[:-1] + (math.inf,)):
            self.assertIsNone(crank_target(bad, 5.1, 62))

    def test_crank_stops_on_stale_authority_and_requires_both_shutters(self):
        from puzzle_aim import crank_step, GEAR, RIGHT_DOOR, LEFT_DOOR
        def matrix(angle, age=0, owner=1):
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            return (10.0 - age, owner, (c, -s, 0, 0, s, c, 0, 84, 0, 0, 1, 86.5))
        observed = {GEAR: matrix(148), RIGHT_DOOR: matrix(14.7), LEFT_DOOR: matrix(-15.1)}
        self.assertEqual(crank_step(observed, 1, 10.0), (None, True))
        for left in (matrix(-9), matrix(-15.1, 2), matrix(-15.1, owner=2)):
            pos, done = crank_step({**observed, LEFT_DOOR: left}, 1, 10.0)
            self.assertFalse(done)
            self.assertIsNotNone(pos)
        for bad in ({}, {GEAR: matrix(9, 1)}, {GEAR: matrix(9, owner=2)}):
            self.assertEqual(crank_step(bad, 1, 10.0), (None, False))

    def test_crank_rejects_stationary_pivot_and_invalid_shutters(self):
        from puzzle_aim import crank_step, CrankMotion, GEAR, RIGHT_DOOR, LEFT_DOOR
        hold = CrankMotion()
        self.assertTrue(hold.moving((1., 2., 3.), 1.))
        self.assertTrue(hold.moving((1., 2., 3.), 1.8))
        self.assertFalse(hold.moving((1.01, 2., 3.), 2.6))
        self.assertTrue(hold.moving((2., 2., 3.), 2.7))
        def closed(angle):
            return (0., 1, (math.cos(angle), 0., 0., 0., math.sin(angle), 1., 0., 0., 0., 0., 1., 0.))
        observed = {GEAR: closed(0), RIGHT_DOOR: closed(math.radians(15)), LEFT_DOOR: closed(math.radians(-15))}
        for bad in ((1e-12, 0, 0, 0, 2.68e-13, 0, 0, 0, 0, 0, 0, 0),
                    observed[RIGHT_DOOR][2][:-1] + (math.nan,)):
            self.assertFalse(crank_step({**observed, RIGHT_DOOR: (0, 1, bad)}, 1, 0.)[1])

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

    def test_top_trunk_tracks_the_ball_on_the_other_side_of_the_hub(self):
        from puzzle_aim import cast_window
        def capture(us, deg):
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            a = frame(us, 42.5 + 3*c, 6.5 + 3*s, cryonis=(1, 0, -1, 0))
            return replace(a, actors=a.actors + (Actor("G", 0xf9ff8411, (2, 42.5 + 7*c, 6.5 + 7*s)),
                                                  Actor("O", 0xf361a91b, (0, 43.1, 2.95))))

        prev, cur = capture(100000, 141.1), capture(200000, 140.2)
        self.assertIsNone(stasis_target(prev, cur))  # le parcours à −125° est conservé
        aim = stasis_target(prev, cur, top=True)
        self.assertAlmostEqual(aim[1], 43.79)
        self.assertAlmostEqual(aim[2], 2.63)
        self.assertTrue(cast_window(moment(cur).angle, top=True))
        self.assertFalse(cast_window(moment(cur).angle))
        self.assertFalse(cast_window(math.radians(155), top=True))
        self.assertFalse(cast_window(math.radians(137.5), top=True))  # grille12d, visée verte trop tardive
        self.assertTrue(cast_window(math.radians(-49)))
        self.assertFalse(cast_window(math.radians(-49), top=True))
        for bad in (capture(200000, 142), replace(cur, busy=True), replace(cur, visit=5),
                    replace(cur, actors=cur.actors[:-1]), replace(cur, cryonis=(0, 0, 0, 0)),
                    replace(cur, actors=cur.actors[:-1] + (Actor("O", 0xf361a91b, (0, 43.1, 10.05)),))):
            self.assertIsNone(stasis_target(prev, bad, top=True))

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
