"""Regressions du pilote de combat a l'arc, sans emulateur ni manette."""

import argparse
import unittest
import zlib

from combat_aim import CAMERA_RATE, BowFighter, carries_bow, move_stick, rate_stick
from ruta_aim import FIRE, GUARD, MARKER, ZR, Sample

# Camera a l'origine regardant vers -z (matrice de vue identite), fovy 0,9 rad, aspect 16/9.
HEADER = b"1000000 5 -1 -1 0 0 0 0 0 1 90000 177777 100000 0 0 0 0 100000 0 0 0 0 100000 0"


def line(us, enemy=b"E,d6e23967,0,0,-2500000,2000,2000", player=b"0 0 0"):
    fields = HEADER.split()
    fields[0] = str(us).encode()
    fields[6:9] = player.split()
    return b"emulator " + MARKER + b" ".join(fields) + b" " + enemy


class Pad:
    def __init__(self):
        self.commands = []
        self.target = 1
        self.hp = {}
        self.enemy_anims = {}

    def pad(self, buttons, **kwargs):
        self.commands.append(buttons)

    def log(self, message):
        pass


def options(**extra):
    base = dict(target="d6e23967", shots=5, arena=None, keep=(10.0, 40.0), arrow_speed=60.0, lead=0.05,
                drop=0.0, lift=0.0, radius=1.5, gain=2.2, snap=0, tolerance=0.025, steady=2, dodge_below=0.5, rate_gain=3.0, heal_below=0.0, heals=0, eat=3, heal_column=1, bow_changes=0)
    base.update(extra)
    return argparse.Namespace(**base)


class CombatAimTests(unittest.TestCase):
    def test_parse_reads_enemy_records(self):
        sample = Sample.parse(line(1000000))
        self.assertEqual(len(sample.enemies), 1)
        enemy = sample.enemies[0]
        self.assertEqual(enemy.key, 0xd6e23967)
        self.assertEqual(enemy.position, (0.0, 0.0, -25.0))
        self.assertEqual((enemy.life, enemy.max_life), (2000, 2000))

    def test_malformed_enemy_record_rejects_sample(self):
        self.assertIsNone(Sample.parse(line(1000000, enemy=b"E,d6e23967,0,0")))

    def test_move_stick_uses_camera_axes(self):
        sample = Sample.parse(line(1000000))
        self.assertEqual(move_stick(sample, 0, -1), (0.0, 1.0))   # devant la camera
        self.assertEqual(move_stick(sample, 1, 0), (1.0, 0.0))    # a droite

    def test_fires_after_two_aligned_samples_and_counts_hit(self):
        pad = Pad()
        fighter = BowFighter(pad, options())
        now = 10.0
        fighter.update(Sample.parse(line(1000000)), now)          # bande l'arc
        self.assertEqual(pad.commands[-1], GUARD | ZR)
        now += 0.4
        fighter.update(Sample.parse(line(1100000)), now)
        fighter.update(Sample.parse(line(1200000)), now + 0.1)
        self.assertEqual(pad.commands[-1], GUARD | FIRE)
        self.assertEqual(fighter.shots, 1)
        fighter.update(Sample.parse(line(1900000, enemy=b"E,d6e23967,0,0,-2500000,1800,2000")), now + 0.9)
        self.assertEqual(fighter.hits, 1)

    def _bomb_phase_shots(self, anim):
        """Seconde phase a la bombe (vie 900/2000 sous 0,5) : nombre de tirs pendant l'animation donnee."""
        pad = Pad()
        pad.enemy_anims["d6e23967"] = (anim, 10.0)
        fighter = BowFighter(pad, options(bomb_below=0.5, bomb_mode="remote", bomb_anims=["BigFireBall"],
                                          fire_anims=["Attack_Cross"], down_floor=0.0))
        low = b"E,d6e23967,0,3000000,-2500000,900,2000"   # acteur releve 3 m au-dessus du sol
        for i, now in enumerate((10.0, 10.4, 10.5, 10.6)):
            fighter.update(Sample.parse(line(1000000 + 100000 * i, enemy=low)), now)
        return fighter.shots

    def test_bomb_phase_holds_fire_behind_barrier(self):
        self.assertEqual(self._bomb_phase_shots("Attack_Tornado"), 0)
        self.assertEqual(self._bomb_phase_shots("DownRecover"), 0)

    def test_bomb_phase_fires_at_floor_when_stunned(self):
        # Au sol (DownWait), le point vise est ramene a la hauteur du joueur : aligne sans bouger la camera.
        self.assertEqual(self._bomb_phase_shots("DownWait"), 1)

    def test_teleport_resets_alignment(self):
        pad = Pad()
        fighter = BowFighter(pad, options())
        fighter.update(Sample.parse(line(1000000)), 10.0)
        fighter.update(Sample.parse(line(1100000)), 10.4)
        fighter.update(Sample.parse(line(1200000, enemy=b"E,d6e23967,2000000,0,-2500000,2000,2000")), 10.5)
        self.assertEqual(fighter.aligned, 0)
        self.assertEqual(fighter.shots, 0)

    def test_rate_stick_inverts_quadratic_camera(self):
        self.assertEqual(rate_stick(0.0, 3.0), 0.0)
        self.assertAlmostEqual(rate_stick(0.1, 3.0), (0.3 / CAMERA_RATE) ** 0.5)   # 0,3 rad/s voulus
        self.assertEqual(rate_stick(-1.0, 3.0), -1.0)                            # sature
        self.assertGreater(abs(rate_stick(0.01, 3.0)), 0.2)                       # pas de zone lente

    def test_carries_bow_from_wpn_stream(self):
        bow = format(zlib.crc32(b"Weapon_Bow_033") & 0xFFFFFFFF, "08x")
        sword = format(zlib.crc32(b"Weapon_Sword_018") & 0xFFFFFFFF, "08x")
        self.assertEqual(carries_bow({}, 10.0), (False, False))                       # pas de flux : inconnu
        self.assertEqual(carries_bow({0: (sword, 9.5), 1: (bow, 9.6)}, 10.0), (True, True))
        self.assertEqual(carries_bow({0: (sword, 9.5), 1: (bow, 5.0)}, 10.0), (True, False))   # arc casse

    def test_partner_damage_is_not_counted_as_own_hit(self):
        pad = Pad()
        fighter = BowFighter(pad, options())
        fighter.update(Sample.parse(line(1000000)), 10.0)
        fighter.update(Sample.parse(line(1100000, enemy=b"E,d6e23967,0,0,-2500000,1900,2000")), 10.1)
        self.assertEqual(fighter.hits, 0)

    def test_too_far_moves_toward_target(self):
        pad = Pad()
        fighter = BowFighter(pad, options(keep=(5.0, 20.0)))
        fighter.update(Sample.parse(line(1000000)), 10.0)
        self.assertEqual(pad.commands[-1], 0)   # deplacement au stick gauche, arc non bande
        self.assertFalse(fighter.drawn)


if __name__ == "__main__":
    unittest.main()
