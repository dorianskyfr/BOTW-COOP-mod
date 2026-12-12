import os
import tempfile
import unittest
from unittest import mock

from pilot import Pilot


class PilotTelemetryTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        with mock.patch("pilot.socket.create_connection") as connect, mock.patch("pilot.threading.Thread"):
            self.pilot = Pilot("127.0.0.1", 47800, os.path.join(directory.name, "pilot.log"))
        self.addCleanup(self.pilot.log_file.close)
        self.sock = connect.return_value
        self.pilot.target = 1

    def test_waiting_for_game_and_resuming_after_a_gap(self):
        with mock.patch("pilot.time.monotonic", return_value=2.0) as clock:
            self.pilot.subscribe_ruta()
            clock.return_value = 2.9
            self.pilot.read_ruta(0)
            clock.return_value = 3.0
            self.pilot.read_ruta(0)
            self.pilot.ruta_frames.append((3.7, b"RUTA 1 sample"))
            self.assertEqual(self.pilot.read_ruta(0), ((3.7, b"RUTA 1 sample"),))
            clock.return_value = 4.6
            self.pilot.read_ruta(0)
            clock.return_value = 4.8
            self.pilot.read_ruta(0)
        self.assertEqual(self.sock.sendall.call_args_list, [mock.call(b"PILOT\n")] + [mock.call(b"RUTASUB 1\n")] * 3)

    def test_does_not_retry_for_a_different_target(self):
        with mock.patch("pilot.time.monotonic", return_value=2.0) as clock:
            self.pilot.subscribe_ruta()
            self.pilot.target = 2
            clock.return_value = 4.0
            self.pilot.read_ruta(0)
        self.assertEqual(self.sock.sendall.call_args_list, [mock.call(b"PILOT\n"), mock.call(b"RUTASUB 1\n")])

    def test_watched_matrix_uses_last_authority_even_if_it_is_not_the_pilot(self):
        self.pilot.track_matrices((0x1234,))
        self.sock.recv.side_effect = [
            b"EMTX 1 5678 9 1 0 0 0 0 1 0 84 0 0 1 86.5\nEMTX 1 1234 9 1 0 ",
            b"0 0 0 1 0 84 0 0 1 86.5\nEMTX 2 1234 5 0 -1 0 0 1 0 0 84 0 0 1 86.5\n",
            b"EMTX 2 1234 5 1 0 0 0 0 1 0 x 0 0 1 86.5\n", b""]
        with mock.patch("pilot.time.monotonic", return_value=2.0):
            self.pilot._reader()
        self.assertEqual(self.pilot.matrices(), {0x1234: (2.0, 2, (0, -1, 0, 0, 1, 0, 0, 84, 0, 0, 1, 86.5))})
        self.pilot.track_matrices(())
        self.assertEqual(self.pilot.matrices(), {})
