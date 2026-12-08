import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PIL import Image

from polaris_aim import A, CAMERA_STICK, UP, Polaris, choose_target, highlighted
from ruta_aim import Metal, Sample


class PolarisTests(unittest.TestCase):
    def setUp(self):
        self.pad = Mock()
        self.controller = Polaris(self.pad, SimpleNamespace(actor="TestMetal", range=13, height=.7, center_y=.525,
                                                            attempt=7, destination=(0, 7, -10)))
        self.controller.visit = 1
        self.sample = SimpleNamespace(visit=1, busy=False, view=True, player=(0, 0, 0), cryonis=(1, 0, -1, 0),
                                      press=(11, 0, 0, 0), metals=(), us=10_000_000,
                                      project=lambda pos: (0, 0, (.01, .01)))

    def detect(self, y, now, key=1):
        self.sample.metals = (Metal(key, (0, y, -4), "TestMetal"),)
        self.sample.us = round(now * 1_000_000)

    def start_grab(self):
        self.detect(1, 10.1)
        with patch("polaris_aim.focus_pixels", return_value=Image.new("RGB", (6, 6), (255, 215, 0))):
            self.controller.update(self.sample, 10.1)
        self.pad.pad.assert_called_once_with(A, ms=450)
        self.sample.press = (12, 0, 0, 0)

    def test_selects_an_object_in_range(self):
        near = Metal(1, (0, 1, -4), "TestMetal")
        chosen = choose_target(self.sample, [Metal(2, (0, 1, -14), "TestMetal"), near], 10, .7)
        self.assertEqual(chosen[0], near)

    def test_magenta_target_does_not_authorize_press(self):
        self.assertFalse(highlighted(Image.new("RGB", (6, 6), (255, 0, 170))))
        self.detect(1, 10.1)
        with patch("polaris_aim.focus_pixels", return_value=Image.new("RGB", (6, 6), (255, 0, 170))):
            self.controller.update(self.sample, 10.1)
        self.assertEqual(self.pad.pad.call_args.args[0], CAMERA_STICK)

    def test_grab_waits_for_the_press_and_two_independent_rises(self):
        self.start_grab()
        self.controller.update(self.sample, 10.3)
        self.assertEqual(self.pad.pad.call_count, 1)
        self.detect(2, 10.8)
        self.controller.update(self.sample, 10.8)
        self.controller.update(self.sample, 10.9)
        self.assertFalse(self.controller.grabbed)
        self.assertEqual(self.pad.pad.call_args.args[0], CAMERA_STICK)
        self.detect(3, 11.1)
        self.controller.update(self.sample, 11.1)
        self.assertTrue(self.controller.grabbed)
        self.assertEqual(self.pad.pad.call_args.args[0], CAMERA_STICK | UP)

    def test_falling_actor_is_never_confirmed_as_grabbed(self):
        self.start_grab()
        for now, y in ((10.8, 3), (11.2, 2), (11.6, 1)):
            self.detect(y, now)
            self.controller.update(self.sample, now)
        self.assertFalse(self.controller.grabbed)

    def test_map_change_forgets_the_old_target_and_press(self):
        self.start_grab()
        self.sample.visit = 2
        self.sample.metals = ()
        self.controller.update(self.sample, 10.4)
        self.assertIsNone(self.controller.request_at)
        self.assertIsNone(self.controller.target)

    def test_a_second_actor_in_the_same_position_is_ignored(self):
        self.start_grab()
        for now, y in ((10.8, 2), (11.2, 3)):
            self.detect(y, now, key=2)
            self.controller.update(self.sample, now)
        self.assertFalse(self.controller.grabbed)
        self.assertEqual(self.pad.pad.call_count, 1)

    def test_metal_telemetry_keeps_its_identity_name_and_body_position(self):
        payload = b"1000000 5 -1 -1 0 0 0 0 0 1 90000 177777 100000 0 0 0 0 100000 0 0 0 0 100000 0"
        sample = Sample.parse(b"RUTA 1 " + payload + b" M,123abcd,0,100000,-400000,SiteBossSwordIronPile")
        self.assertEqual(sample.metals, (Metal(0x123ABCD, (0, 1, -4), "SiteBossSwordIronPile"),))
