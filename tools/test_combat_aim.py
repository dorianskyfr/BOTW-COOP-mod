"""Regressions du pilote de combat a l'arc, sans emulateur ni manette."""

import argparse
import unittest
import zlib
from unittest import mock

from combat_aim import CAMERA_RATE, X_BUTTON, Y_BUTTON, ZL, BowFighter, carries_bow, move_stick, rate_stick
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

    def test_parse_reads_boss_sequence(self):
        sample = Sample.parse(line(1000000, enemy=b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,12,Attack_Eye_Start"))
        self.assertEqual(len(sample.enemies), 1)
        self.assertEqual(sample.boss_seq, (0x67c1183, 12, "Attack_Eye_Start"))
        self.assertIsNone(Sample.parse(line(1000000, enemy=b"S,67c1183,12")))

    def test_parries_laser_announced_by_boss_sequence(self):
        """Laser de Ganon (champ S) : ZL tenu, A une fois sur deux ; plus de parade apres la fenetre."""
        from combat_aim import A_BUTTON
        pad = Pad()
        fighter = BowFighter(pad, options(target="67c1183", parry_anims=["Attack_Eye_Start"], parry_window=6.0))
        boss = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,3,Attack_Eye_Start"
        fighter.update(Sample.parse(line(1000000, enemy=boss)), 10.0)
        fighter.update(Sample.parse(line(1100000, enemy=boss)), 10.2)
        self.assertEqual(pad.commands[-3:], [Y_BUTTON, ZL | A_BUTTON, ZL])   # Y : arme sortie, bouclier possible
        self.assertEqual(fighter.parries, 1)
        self.assertEqual(pad.enemy_anims["067c1183"], ("Attack_Eye_Start", 10.0))
        fighter.update(Sample.parse(line(1200000, enemy=boss)), 16.5)
        self.assertNotIn(pad.commands[-1], (ZL, ZL | A_BUTTON))

    def test_timed_parry_presses_once_at_delay(self):
        from combat_aim import A_BUTTON
        pad = Pad()
        fighter = BowFighter(pad, options(target="67c1183", parry_anims=["Attack_Eye_Start"], parry_window=12.0,
                                          parry_delays=[0.5]))
        boss = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,3,Attack_Eye_Start"
        for i, now in enumerate((10.0, 10.3, 10.6, 10.8)):
            fighter.update(Sample.parse(line(1000000 + 100000 * i, enemy=boss)), now)
        self.assertEqual(pad.commands[-4:], [ZL, ZL, ZL | A_BUTTON, ZL])
        self.assertEqual(pad.commands.count(ZL | A_BUTTON), 1)
        # Fin du laser : parade notee ratee.
        end = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,4,Attack_Eye_End"
        fighter.update(Sample.parse(line(1500000, enemy=end)), 18.0)
        self.assertIsNone(fighter.parry_try)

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

    def test_explicit_target_at_zero_releases_controls(self):
        pad = Pad()
        fighter = BowFighter(pad, options())
        fighter.update(Sample.parse(line(1000000)), 10.0)
        fighter.update(Sample.parse(line(1100000, enemy=b"E,d6e23967,0,0,-2500000,0,2000")), 10.1)
        self.assertEqual(fighter.last_life, 0)
        self.assertEqual(pad.commands[-1], 0)
        self.assertFalse(fighter.drawn)
        self.assertEqual(fighter.hits, 0)

    def test_heal_without_effect_stops_menu_heals(self):
        # Essai aim8 : curseur du menu hors des aliments, chaque « soin » retirait une armure.
        pad = Pad()
        pad.hp[1] = (20, 80)
        fighter = BowFighter(pad, options(heal_below=0.4, heals=5, eat=1))
        clock = [100.0]
        with mock.patch("combat_aim.time.sleep"), mock.patch("combat_aim.time.monotonic", lambda: clock[0]):
            fighter.update(Sample.parse(line(1000000)), 100.0)
            self.assertEqual(fighter.heals, 1)
            clock[0] = 107.0
            fighter.update(Sample.parse(line(1100000)), 107.0)
            # Un premier echec isole laisse un nouvel essai (ganon11, ganon12 : menu non ouvert pendant une decharge).
            self.assertFalse(getattr(fighter, "heal_broken", False))
            clock[0] = 120.0
            fighter.update(Sample.parse(line(1200000)), 120.0)
            self.assertEqual(fighter.heals, 2)
            clock[0] = 127.0
            fighter.update(Sample.parse(line(1300000)), 127.0)
            clock[0] = 140.0
            fighter.update(Sample.parse(line(1400000)), 140.0)
        self.assertEqual(fighter.heals, 2)
        self.assertTrue(fighter.heal_broken)

    def test_melee_dodges_after_delay_then_strikes(self):
        # Essai aim9 : fleches parees par le bouclier du Fleau de la Foudre ; esquive puis Y sur son attaque.
        pad = Pad()
        pad.enemy_anims["d6e23967"] = ("Attack", 10.0)
        fighter = BowFighter(pad, options(keep=(0.0, 40.0), melee=True, melee_anims=["Attack"], dodge_kinds=["side"],
                                          dodge_delays=[0.3], dodge_range=14.0, flurry=1.0))
        near = b"E,d6e23967,0,0,-500000,2000,2000"
        fighter.update(Sample.parse(line(1000000, enemy=near)), 10.1)
        self.assertEqual(pad.commands[-1], ZL)                 # attente du delai, garde verrouillee
        fighter.update(Sample.parse(line(1100000, enemy=near)), 10.5)
        self.assertEqual(pad.commands[-1], ZL | X_BUTTON)      # saut de cote
        fighter.update(Sample.parse(line(1200000, enemy=near)), 11.1)
        self.assertEqual(pad.commands[-1], ZL)                 # s'approche sans lancer de coup a 5 m
        close = b"E,d6e23967,0,0,-300000,2000,2000"
        fighter.update(Sample.parse(line(1300000, enemy=close)), 11.2)
        self.assertEqual(pad.commands[-1], ZL | Y_BUTTON)
        fighter.update(Sample.parse(line(1400000, enemy=close)), 11.4)
        self.assertEqual(pad.commands[-1], ZL)                 # relache Y, sans perdre le verrouillage
        fighter.update(Sample.parse(line(1500000, enemy=b"E,d6e23967,0,0,-300000,1900,2000")), 11.7)
        self.assertEqual(pad.commands[-1], ZL | Y_BUTTON)
        self.assertEqual(fighter.melee_hits, 1)
        self.assertFalse(fighter.drawn)

    def test_strikes_as_soon_as_rebound_opens(self):
        pad = Pad()
        pad.enemy_anims["d6e23967"] = ("Rebound", 10.0)
        fighter = BowFighter(pad, options(keep=(0.0, 40.0), melee=True, melee_anims=["Rebound"],
                                          dodge_kinds=["strike"], dodge_delays=[0.0], dodge_range=14.0, flurry=1.0))
        near = b"E,d6e23967,0,0,-300000,2000,2000"
        for i, now in enumerate((10.1, 10.2, 10.3)):
            fighter.update(Sample.parse(line(1000000 + i * 100000, enemy=near)), now)
        self.assertEqual(pad.commands[-1], ZL | Y_BUTTON)

    def test_teleport_cancels_the_melee_window(self):
        pad = Pad()
        pad.enemy_anims["d6e23967"] = ("Rebound", 10.0)
        fighter = BowFighter(pad, options(keep=(0.0, 40.0), melee=True, melee_anims=["Rebound"],
                                          dodge_kinds=["strike"], dodge_delays=[0.0], dodge_range=14.0, flurry=1.5))
        near = b"E,d6e23967,0,0,-300000,2000,2000"
        fighter.update(Sample.parse(line(1000000, enemy=near)), 10.1)
        fighter.update(Sample.parse(line(1100000, enemy=near)), 10.2)
        self.assertEqual(pad.commands[-1], ZL | Y_BUTTON)
        far = b"E,d6e23967,0,0,-1500000,2000,2000"
        fighter.update(Sample.parse(line(1200000, enemy=far)), 10.3)
        fighter.update(Sample.parse(line(1300000, enemy=far)), 10.6)
        self.assertEqual(fighter.flurry_until, 0.0)
        self.assertEqual(pad.commands[-1], ZL)

    def test_too_far_moves_toward_target(self):
        pad = Pad()
        fighter = BowFighter(pad, options(keep=(5.0, 20.0)))
        fighter.update(Sample.parse(line(1000000)), 10.0)
        self.assertEqual(pad.commands[-1], 0)   # deplacement au stick gauche, arc non bande
        self.assertFalse(fighter.drawn)


if __name__ == "__main__":
    unittest.main()
