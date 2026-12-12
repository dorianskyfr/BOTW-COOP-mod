import math
import unittest
from dataclasses import replace

from ruta_aim import Actor, BODY_LIFT, FIRE, GUARD, MARKER, RoutePilot, Sample, ZR, predicted


LINE = (b"emulator " + MARKER
        + b"1000000 5 1 0 0 0 0 31000000 0 1 157080 200000 "
        + b"100000 0 0 0 0 100000 0 -31000000 0 0 100000 0 B,ff,200000,31100000,-1000000")


class Pad:
    def __init__(self):
        self.commands = []

    def pad(self, buttons, **kwargs):
        self.commands.append(buttons)

    def log(self, message):
        pass


class RutaAimTest(unittest.TestCase):
    def test_medoh_battery_preserves_world_position(self):
        s = Sample.parse(LINE + b" H,31b02413,-371749000,66705000,-189976000")
        self.assertEqual(s.actors[-1], Actor("H", 0x31b02413, (-3717.49, 667.05, -1899.76)))

    def test_mobile_puzzle_preserves_map_ids_and_signed_coordinates(self):
        sample = Sample.parse(LINE + b" T,e725babb,50000,3951000,678000 G,f9ff8411,200000,3553000,715000"
                              b" O,f361a91b,0,4480000,373000 D,e890934c,0,4311000,-580000")
        self.assertEqual(sample.actors[1:], (
            Actor("T", 0xe725babb, (0.5, 39.51, 6.78)),
            Actor("G", 0xf9ff8411, (2.0, 35.53, 7.15)),
            Actor("O", 0xf361a91b, (0.0, 44.80, 3.73)),
            Actor("D", 0xe890934c, (0.0, 43.11, -5.8))))

    def setUp(self):
        self.sample = Sample.parse(LINE)
        self.pad = Pad()
        self.route = RoutePilot(self.pad, 2)

    def test_parses_camera_and_actor(self):
        self.assertEqual(self.sample.visit, 5)
        self.assertEqual(self.sample.actors, (Actor("B", 255, (2, 311, -10)),))
        yaw, pitch, screen = self.sample.project(self.sample.actors[0].position)
        self.assertAlmostEqual(yaw, math.atan2(2, 10))
        self.assertAlmostEqual(pitch, math.atan2(1, math.hypot(2, 10)))
        self.assertAlmostEqual(screen[0], 0.1, places=5)
        self.assertAlmostEqual(screen[1], 0.1, places=5)
        self.assertIsNone(self.sample.project((0, 310, 10))[2])
        self.assertIsNone(Sample.parse(LINE.rsplit(b",", 1)[0]))

    def test_reads_direct_sample_and_game_input_timestamps(self):
        body = LINE.split(MARKER, 1)[1]
        sample = Sample.parse(b"RUTA 2 " + body + b" P,6,1020000,1040000,1120000")
        self.assertIsNotNone(sample)
        self.assertEqual(sample.actors, self.sample.actors)
        self.assertEqual(sample.press, (6, 1020000, 1040000, 1120000))

    def test_timing_report_can_be_printed_on_windows(self):
        reports = []
        self.pad.log = lambda message: reports.append(message.encode("cp1252"))
        sample = replace(self.sample, actors=(Actor("B", 255, (0, 310, -10)),))
        self.route.update(sample, 10.0)
        aimed = replace(sample, us=1050000)
        self.route.update(aimed, 10.5, arrived=10.49)
        release = replace(aimed, us=1350000, press=(6, 1070000, 1080000, 1320000))
        self.route.update(release, 10.8)
        self.assertTrue(any(b"20.0 ms" in report and b"10.0 ms" in report for report in reports))
        self.assertTrue(any(b"240.0 ms" in report for report in reports))

    def test_lead_ignores_actor_and_visit_discontinuities(self):
        actor = self.sample.actors[0]
        moved = replace(actor, position=(3, 312, -11))
        current = replace(self.sample, us=1100000, actors=(moved,))
        self.assertEqual(predicted(moved, current, self.sample, 0.1), (4, 313, -12))
        self.assertEqual(predicted(moved, current, replace(self.sample, visit=4), 0.1), moved.position)
        self.assertEqual(predicted(moved, current, replace(self.sample, us=560000), 0.1), moved.position)
        self.assertEqual(predicted(moved, current, replace(self.sample, actors=()), 0.1), moved.position)

    def test_cryonis_needs_two_observations_of_the_same_projectile(self):
        sample = replace(self.sample, actors=(Actor("B", 255, (0, 310, -10)),))
        self.route.update(sample, 10.0)
        self.assertEqual(self.pad.commands, [0x40])
        next_sample = replace(sample, us=sample.us + 50000, actors=(Actor("B", 256, (0, 310, -10)),))
        self.route.update(next_sample, 10.4)
        self.assertNotIn(0x1, self.pad.commands)
        self.route.update(replace(next_sample, us=next_sample.us + 50000), 10.5)
        self.assertEqual(self.pad.commands[-1], 0x1)
        self.assertEqual(self.route.ice_actions, 1)

    def test_adjacent_samples_from_one_log_read_can_aim_cryonis(self):
        sample = replace(self.sample, actors=(Actor("B", 255, (0, 310, -10)),))
        self.route.update(sample, 10.0)
        next_sample = replace(sample, us=sample.us + 50000)
        self.route.update(next_sample, 10.5, sample)
        self.assertEqual(self.pad.commands, [0x40, 0x1])
        self.assertEqual(self.route.ice_actions, 1)

    def test_cryonis_keeps_the_reticle_after_a_when_still_in_combat(self):
        sample = replace(self.sample, actors=(Actor("B", 255, (0, 310, -10)),))
        self.route.update(sample, 10.0)
        aimed = replace(sample, us=1050000)
        self.route.update(aimed, 10.5)
        next_target = replace(sample, us=1620000, actors=(Actor("B", 256, (0, 310, -20)),))
        self.route.update(next_target, 11.07, replace(next_target, us=1587000))
        self.assertEqual(self.pad.commands, [0x40, 0x1, 0x1])

    def test_projectile_covers_more_of_the_reticle_when_close(self):
        for x, depth, expected in ((3.0, 10.0, 1), (7.2, 24.0, 0)):
            with self.subTest(depth=depth):
                pad = Pad()
                route = RoutePilot(pad, 0)
                sample = replace(self.sample, actors=(Actor("B", 255, (x, 310, -depth)),))
                route.update(sample, 10.0)
                route.update(replace(sample, us=sample.us + 50000), 10.5)
                self.assertEqual(route.ice_actions, expected)

    def test_cascade_uses_an_observed_opening(self):
        sample = replace(self.sample, chance=1, player=(3636.5, 318, -171.5))
        self.route.update(sample, 10.0)
        self.assertEqual(self.pad.commands, [0x1])
        self.assertEqual(self.route.climb_at, 10.0)

    def test_busy_or_unreadable_state_releases_bow_without_b(self):
        # L'annulation par GUARD seul faisait envoyer ZR+B par le module, et B fait lacher Sidon (essai ruta8) :
        # le pilote relache ZR une seule fois.
        sample = replace(self.sample, chance=1, player=(0, 323, 0), actors=(Actor("W", 6, (0, 310, -10)),))
        self.route.update(sample, 10.0)
        self.assertEqual(self.pad.commands, [GUARD | ZR])
        self.route.update(replace(sample, busy=True), 10.1)
        self.route.update(replace(sample, chance=-1), 10.5)
        self.assertEqual(self.pad.commands, [GUARD | ZR, GUARD | FIRE])
        self.assertFalse(any(command & 0x2 for command in self.pad.commands))


class Sticks(Pad):
    def __init__(self):
        super().__init__()
        self.sticks = []

    def pad(self, buttons, **kwargs):
        super().pad(buttons)
        self.sticks.append(kwargs)


class ArrowAimTest(unittest.TestCase):
    def setUp(self):
        self.sample = Sample.parse(LINE)

    def run_arrow(self, heights, target):
        pad = Sticks()
        route = RoutePilot(pad, 4)
        for i, y in enumerate(heights):
            sample = replace(self.sample, chance=1, us=1000000 + i * 50000, player=(0, y, 0),
                             actors=(Actor("V", 6, target),))
            route.update(sample, 10.0 + i * 0.3)
        return pad, route

    def test_rising_preaims_from_the_apex(self):
        # Cible au-dessus du réticule : en descente le pilote lève la caméra, en montée il la baisse déjà.
        rising, _ = self.run_arrow((330, 340), (0, 340, -40))
        falling, _ = self.run_arrow((345, 340), (0, 340, -40))
        self.assertLess(rising.sticks[-1]["ly"], 0)
        self.assertGreater(falling.sticks[-1]["ly"], 0)

    def test_fires_on_first_aligned_sample_after_apex(self):
        pad, route = self.run_arrow((330, 323), (0.5, 310 - BODY_LIFT, -60))
        self.assertEqual(pad.commands[-1], GUARD | FIRE)
        self.assertEqual(route.shots, 1)

    def test_destroyed_weak_points_persist_between_runs(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "hits.json")
            first = RoutePilot(Sticks(), 4)
            first.load_hits(path)
            first.weak_mask, first.shot_target = 0, 6
            first.update(replace(self.sample, chance=1, broken=0b0100, player=(0, 323, 0), actors=()), 10.0)
            second = RoutePilot(Sticks(), 4)
            second.load_hits(path)
            self.assertEqual(second.hit_targets, {6})
            pad, route = Sticks(), second
            route.pilot = pad
            sample = replace(self.sample, chance=1, player=(0, 323, 0), actors=(Actor("V", 6, (0.5, 310 - BODY_LIFT, -60)),))
            route.update(sample, 11.0)
            self.assertEqual(pad.commands, [])  # seul point visible déjà détruit : aucune visée

    def test_does_not_fire_outside_orb_tolerance(self):
        pad, route = self.run_arrow((330, 323), (4.0, 310 - BODY_LIFT, -60))
        self.assertEqual(route.shots, 0)
        self.assertGreater(pad.sticks[-1]["lx"], 0)


if __name__ == "__main__":
    unittest.main()
