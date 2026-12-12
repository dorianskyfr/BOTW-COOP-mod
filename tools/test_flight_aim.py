"""Contrôles du pilote de l'exercice de Teba, sans données du jeu."""
from dataclasses import replace
import unittest

from flight_aim import AimLock, flight_targets, in_range, aim
from ruta_aim import Sample

VIEW = (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0)
OBS = Sample(100, 2, 0, 0, 0, False, (0, 0, 0), 0.9, 1.77, VIEW, ())


def target(key, y, kind="TwnObj_FlightTraningTarget_A_01"):
    return {"UnitConfigName": kind, "HashId": key, "Translate": [1, y, 3]}


class Training(unittest.TestCase):
    def test_only_created_by_quest(self):
        controller = dict(target(1, 3, "LinkTagAnd"), LinksToObj=[
            {"DefinitionName": "Create", "DestUnitHashId": 2},
            {"DefinitionName": "Create", "DestUnitHashId": 4},
            {"DefinitionName": "Sensor", "DestUnitHashId": 3},
            {"DefinitionName": "Create", "DestUnitHashId": 5},
        ])
        controller["!Parameters"] = {"SaveFlag": "Wind_Relic_TargetONOFF"}
        objects = [controller, target(2, 20), target(3, 10), target(4, 30),
                   target(5, 25, "Other"), target(6, 40)]
        self.assertEqual(flight_targets(objects), [(4, (1, 30, 3)), (2, (1, 20, 3))])

    def test_require_known_range(self):
        self.assertTrue(in_range((-3830, 269, -2300)))
        self.assertFalse(in_range((-3798, 735, -2314)))
        self.assertFalse(in_range((0, 205, 0)))
        self.assertFalse(in_range((float("nan"), 205, 0)))

    def test_flight_center_below_anchor(self):
        self.assertEqual(aim(OBS, (0, 2, -42)), (0, 0, (0, 0)))

    def test_projection(self):
        centered = aim(OBS, (0, 0, -30), 0, 0)
        self.assertEqual(centered, (0, 0, (0, 0)))
        self.assertGreater(aim(OBS, (0, 0, -30), 0.001, 0)[1], 0)
        self.assertIsNone(aim(replace(OBS, busy=True), (0, 0, -30), 0, 0))
        self.assertIsNone(aim(replace(OBS, view=()), (0, 0, -30), 0, 0))

    def test_two_distinct_fresh_frames_same_visit(self):
        clip = AimLock()
        self.assertFalse(clip.ready(OBS, 2.0, False))
        self.assertFalse(clip.ready(OBS, 2.1, True))
        self.assertFalse(clip.ready(OBS, 2.2, True))
        self.assertFalse(clip.ready(replace(OBS, us=130), 2.3, True))
        self.assertTrue(clip.ready(replace(OBS, us=160), 2.36, True))
        self.assertFalse(clip.ready(replace(OBS, us=190), 2.74, True))
        self.assertFalse(clip.ready(replace(OBS, visit=3, us=220), 2.81, True))

    def test_reset_after_missed_alignment(self):
        clip = AimLock()
        for i, aligned in enumerate((True, False, True, False, True)):
            self.assertFalse(clip.ready(replace(OBS, us=100+i), 2+i/10, aligned))


if __name__ == "__main__":
    unittest.main()
