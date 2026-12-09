"""Regressions du pilote de combat a l'arc, sans emulateur ni manette."""

import argparse
import unittest
import zlib
from dataclasses import replace
from unittest import mock

from beast_aim import plan_flank
from combat_aim import CAMERA_RATE, X_BUTTON, Y_BUTTON, ZL, BowFighter, carries_bow, eye_normal, move_stick, orbit_offset, rate_stick
from ruta_aim import FIRE, GUARD, MARKER, ZR, Enemy, Sample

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
        fighter.drawn = True
        fighter.update(Sample.parse(line(1000000, enemy=boss)), 10.0)
        fighter.update(Sample.parse(line(1100000, enemy=boss)), 10.2)
        # Fleche relachee, commande neutre le temps de l'annulation de visee du module, puis Y : arme sortie.
        self.assertEqual(pad.commands[-5:], [GUARD | FIRE, 0, Y_BUTTON, ZL | A_BUTTON, ZL])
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

    def test_parse_reads_frame_clock(self):
        sample = Sample.parse(line(1000000, enemy=b"F,1200,1150,1190,8,52,0"))
        self.assertEqual(sample.frames, (1200, 1150, 1190, 8, 52, 0))
        self.assertIsNone(Sample.parse(line(1000000, enemy=b"F,1200,1150")))

    def test_frame_parry_asks_module_and_logs_impact(self):
        """--parry-frames : ZL et bit 40 avec l'image visee, tenus 400 ms ; impact compte en images."""
        from combat_aim import PARRY_FRAME

        class KwPad(Pad):
            def __init__(self):
                super().__init__()
                self.calls, self.lines = [], []

            def pad(self, buttons, **kwargs):
                super().pad(buttons)
                self.calls.append((buttons, kwargs))

            def log(self, message):
                self.lines.append(message)

        pad = KwPad()
        fighter = BowFighter(pad, options(target="67c1183", parry_anims=["Attack_Eye_Start", "Attack_Eye_End"],
                                          parry_window=12.0, parry_frames=[30, 34], parry_arm=100))
        boss = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,3,Attack_Eye_Start F,1000,1000,0,0,80,0"
        fighter.update(Sample.parse(line(1000000, enemy=boss)), 10.0)
        self.assertEqual(pad.calls[-1], (ZL, {"lx": 0, "ms": 400}))           # annonce : bouclier seul
        armed = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,3,Attack_Eye_Start F,1105,1000,0,0,80,0"
        fighter.update(Sample.parse(line(1100000, enemy=armed)), 18.0)
        self.assertEqual(pad.calls[-1], (ZL | PARRY_FRAME, {"lx": 30, "ms": 400}))
        # Attack_Eye_End : meme parade (pas de Y ni de nouveau cycle), rayon encaisse a +6.
        end = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,4,Attack_Eye_End F,1120,1112,1118,18,62,1142"
        fighter.update(Sample.parse(line(1200000, enemy=end)), 18.6)
        self.assertEqual(fighter.parries, 1)
        self.assertEqual(pad.calls[-1], (ZL | PARRY_FRAME, {"lx": 30, "ms": 400}))
        self.assertTrue(any("image +6" in text and "18 quarts" in text for text in pad.lines))
        self.assertTrue(any("A de parade a l'image +30" in text for text in pad.lines))
        wait = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,5,Wait F,1160,1150,1118,18,62,1142"
        fighter.update(Sample.parse(line(1300000, enemy=wait)), 21.0)
        self.assertTrue(any("parade n.1 (image +30 d'Attack_Eye_End) : rate, rayon encaisse" in text for text in pad.lines))

    def test_parry_lead_aims_before_predicted_impact(self):
        from combat_aim import PARRY_FRAME, laser_impact_frame
        self.assertEqual([laser_impact_frame(d) for d in (22.3, 28.5, 31.5, 40.1)], [5, 6, 7, 9])
        pad = Pad()
        calls = []
        pad.pad = lambda buttons, **kwargs: calls.append((buttons, kwargs))
        fighter = BowFighter(pad, options(target="67c1183", parry_anims=["Attack_Eye_Start", "Attack_Eye_End"],
                                          parry_window=12.0, parry_frames=[], parry_lead=[1], parry_arm=100))
        # Boss a 25 m : impact prevu a +5, A a +4.
        end = b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,4,Attack_Eye_End F,1113,1112,0,0,80,0"
        fighter.update(Sample.parse(line(1000000, enemy=b"E,67c1183,0,0,-2500000,8000,8000 S,67c1183,3,Attack_Eye_Start "
                                                         b"F,1000,1000,0,0,80,0")), 10.0)
        fighter.update(Sample.parse(line(1100000, enemy=end)), 19.0)
        self.assertEqual(calls[-1], (ZL | PARRY_FRAME, {"lx": 4, "ms": 400}))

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

    def test_weak_point_is_aimed_and_target_life_counts_hit(self):
        """Bete du Fleau : le point faible (autre cle, pres de la cible) est vise ; la touche se lit sur la
        vie de la cible. La cible elle-meme est hors de l'axe : sans point faible, pas de tir aligne."""
        pad = Pad()
        fighter = BowFighter(pad, options(target="9b3e2eff", weak_near=40.0))
        beast = b"E,9b3e2eff,2000000,0,-3000000,8,8"          # 20 m a droite : loin du reticule
        weak = b" E,1234abcd,0,0,-2500000,-1,-1"               # droit devant
        now = 10.0
        for i in range(3):
            fighter.update(Sample.parse(line(1000000 + 100000 * i, enemy=beast + weak)), now + 0.4 * (i > 0) + 0.1 * i)
        self.assertEqual(fighter.weak_key, 0x1234abcd)
        self.assertEqual(fighter.shots, 1)
        fighter.update(Sample.parse(line(1900000, enemy=b"E,9b3e2eff,2000000,0,-3000000,7,8" + weak)), now + 1.4)
        self.assertEqual(fighter.hits, 1)

    def test_parse_distinguishes_damage_masks_from_active_eyes(self):
        sample = Sample.parse(line(1000000, enemy=b"Q,211,4,13,3,3fff7,ffffffff K,0,0,0,-250"))
        self.assertEqual(sample.weak_mask, 0x211)
        self.assertEqual(sample.weak_last, 3)
        self.assertEqual(sample.weak_damage_masks, (0x3fff7, 0xffffffff))
        self.assertIsNone(Sample.parse(line(1000000, enemy=b"Q,0,4,13,3,40000,0")))

    def test_parse_reads_beast_weak_points_written_as_w_after_q(self):
        # Ligne reelle de ganon16 (J1) : le module d'alors ecrivait W au lieu de K apres Q.
        line = (b"RUTA 1 28834960001 1 -1 -1 0 0 -21828134 13269212 99141613 1 95993 177777 -99867 0 5144 "
                b"-26899801 359 99755 6974 -20036476 -5132 6983 -99623 96280139 P,6764,27988140536,27988263543,"
                b"27988292375 C,0,0,-1,0 F,26654,26523,15685,8,48,16602 Q,211,15 W,0,-2335,1325,5178 "
                b"W,4,-2560,1374,5681 W,9,-2172,1367,5997")
        sample = Sample.parse(line)
        self.assertIsNotNone(sample)
        self.assertEqual(sample.weak_mask, 0x211)
        self.assertEqual(sample.weak_events, 15)
        self.assertEqual([index for index, _ in sample.weak_points], [0, 4, 9])
        self.assertEqual(sample.weak_points[0][1], (-233.5, 132.5, 517.8))
        self.assertEqual(sample.actors, ())

    def test_parse_reads_active_bit_of_weak_points(self):
        base = (b"RUTA 1 28834960001 1 -1 -1 0 0 -21828134 13269212 99141613 1 95993 177777 -99867 0 5144 "
                b"-26899801 359 99755 6974 -20036476 -5132 6983 -99623 96280139 ")
        sample = Sample.parse(base + b"Q,211,15 K,0,-2335,1325,5178,1 K,4,-2560,1374,5681,0 K,9,-2172,1367,5997")
        self.assertIsNotNone(sample)
        self.assertEqual([index for index, _ in sample.weak_points], [0, 4, 9])
        self.assertEqual(sample.weak_active, frozenset({0}))
        self.assertEqual((sample.weak_calls, sample.weak_last), (-1, -1))
        later = Sample.parse(base + b"Q,211,15,42,9 K,9,-2172,1367,5997,0")
        self.assertIsNotNone(later)
        self.assertEqual((later.weak_calls, later.weak_last), (42, 9))
        rotated = Sample.parse(base + b"Q,211,15,42,9 K,9,-2172,1367,5997,1,0,0,100,0,100,0,-100,0,0")
        self.assertIsNotNone(rotated)
        self.assertEqual(rotated.weak_active, frozenset({9}))
        self.assertEqual(rotated.weak_rot, ((9, (0.0, 0.0, 1.0, 0.0, 1.0, 0.0, -1.0, 0.0, 0.0)),))

    def test_eye_normal_picks_outward_axis(self):
        # La normale est l'axe local le plus aligne avec centre -> point, oriente vers l'exterieur.
        rot = (0.0, 0.0, 1.0, 0.0, 1.0, 0.0, -1.0, 0.0, 0.0)   # colonnes : x=(0,0,-1), y=(0,1,0), z=(1,0,0)
        normal, axis, dots = eye_normal(rot, (10.0, 5.0, 0.0), (0.0, 5.0, 0.0))
        self.assertEqual(axis, 2)
        self.assertEqual(normal, (1.0, 0.0, 0.0))
        normal, axis, _ = eye_normal(rot, (0.0, 5.0, 10.0), (0.0, 5.0, 0.0))
        self.assertEqual((axis, normal), (0, (-0.0, -0.0, 1.0)))
        self.assertIsNone(eye_normal(rot, (0.0, 15.0, 0.0), (0.0, 5.0, 0.0)))   # oeil vers le haut
        self.assertEqual([orbit_offset(s, True) for s in range(5)], [0, 1, -1, 2, -2])
        self.assertEqual([orbit_offset(s, False) for s in range(3)], [0, 1, 2])

    def test_parse_reads_beast_weak_points(self):
        sample = Sample.parse(line(1000000, enemy=b"Q,80000004,3 K,2,0,0,-250 K,17,10,20,-300 E,9b3e2eff,0,0,-3000000,8,8"))
        self.assertEqual((sample.weak_mask, sample.weak_events), (0x80000004, 3))
        self.assertEqual(sample.weak_points, ((2, (0.0, 0.0, -25.0)), (17, (1.0, 2.0, -30.0))))
        self.assertIsNone(Sample.parse(line(1000000, enemy=b"Q,4")))

    def test_beast_aims_lit_weak_point_and_never_the_body(self):
        """Point allume (bit 2) droit devant : vise et tire ; la touche se lit sur la vie de la Bete (8 -> 7).
        Masque vide : arc relache, aucun tir sur le corps."""
        pad = Pad()
        pad.carried = {1: {0: ("e2275888", 9.9)}}
        fighter = BowFighter(pad, options(target="9b3e2eff", weak_near=40.0))
        lit = b"Q,4,1 K,2,0,0,-250 K,5,200,0,-300 E,9b3e2eff,2000000,0,-3000000,8,8"
        for i in range(3):
            fighter.update(Sample.parse(line(1000000 + 100000 * i, enemy=lit)), 10.0 + 0.4 * (i > 0) + 0.1 * i)
        self.assertEqual(fighter.weak_key, 0x7EA00002)
        self.assertEqual(fighter.shots, 1)
        fighter.update(Sample.parse(line(1900000, enemy=lit.replace(b",8,8", b",7,8"))), 11.4)
        self.assertEqual(fighter.hits, 1)

        idle = BowFighter(Pad(), options(target="9b3e2eff", weak_near=40.0))
        dark = b"Q,0,4 K,2,0,0,-250 E,9b3e2eff,0,0,-2500000,8,8"   # corps droit devant, aucun point allume
        for i in range(4):
            idle.update(Sample.parse(line(1000000 + 100000 * i, enemy=dark)), 10.0 + 0.4 * i)
        self.assertEqual(idle.shots, 0)

    def test_beast_aim_cancels_without_firing_when_native_points_go_dark(self):
        pad = Pad()
        fighter = BowFighter(pad, options(target="9b3e2eff"))
        beast = b" E,9b3e2eff,0,0,-2500000,8,8"
        lit = b"Q,80000000,3 K,17,0,0,-250" + beast
        fighter.update(Sample.parse(line(1000000, enemy=lit)), 10.0)
        self.assertTrue(fighter.drawn)
        fighter.update(Sample.parse(line(1100000, enemy=b"Q,0,4" + beast)), 10.4)
        self.assertFalse(fighter.drawn)
        self.assertIsNone(fighter.weak_key)
        self.assertIn(GUARD, pad.commands)
        self.assertNotIn(GUARD | FIRE, pad.commands)

    def test_beast_pilot_waits_for_the_selected_eye_and_cancels_when_it_closes(self):
        pad = Pad()
        fighter = BowFighter(pad, options(target="9b3e2eff", weak_index=0))
        bodies = b" K,0,0,0,-250 K,4,0,0,-250 E,9b3e2eff,0,0,-2500000,8,8"
        fighter.update(Sample.parse(line(1000000, enemy=b"Q,10,1" + bodies)), 10.0)
        self.assertFalse(fighter.drawn)
        fighter.update(Sample.parse(line(1100000, enemy=b"Q,11,2" + bodies)), 10.4)
        self.assertTrue(fighter.drawn)
        self.assertEqual(fighter.weak_key, 0x7EA00000)
        fighter.update(Sample.parse(line(1200000, enemy=b"Q,10,3" + bodies)), 10.8)
        self.assertFalse(fighter.drawn)
        self.assertEqual(fighter.shots, 0)

    def test_beast_changes_targets_when_only_another_candidate_remains_open(self):
        fighter = BowFighter(Pad(), options(target="9b3e2eff", weak_candidates=[3, 4, 5]))
        boss = b" E,9b3e2eff,0,0,-2500000,8,8"
        bodies = b" K,0,0,0,-250 K,3,0,0,-250 K,4,0,0,-250 K,9,0,0,-250"
        first = Sample.parse(line(1000000, enemy=b"Q,211,2" + bodies + boss))
        fighter.update(first, 10.0)
        self.assertEqual(fighter.weak_key, 0x7EA00004)
        second = Sample.parse(line(1100000, enemy=b"Q,828,4" + bodies + boss))
        fighter.update(second, 10.4)
        self.assertEqual(fighter.weak_key, 0x7EA00003)

    def test_beast_pilot_does_not_count_partner_damage_during_a_local_shot(self):
        pad = Pad()
        fighter = BowFighter(pad, options(target="9b3e2eff", weak_index=0))
        fighter.pending = (10.0, 8, 18.0, "(+0.0, +0.0)")
        fighter.pending_eye = (0, 10)
        fighter.last_life = 8
        boss = b" E,9b3e2eff,0,0,-2500000,7,8"
        fighter.update(Sample.parse(line(1000000, enemy=b"Q,0,2,10,-1,0,23ffe" + boss)), 10.3)
        self.assertEqual(fighter.hits, 0)
        self.assertIsNotNone(fighter.pending)
        fighter.update(Sample.parse(line(1100000, enemy=b"Q,0,2,11,0,0,23ffe" + boss)), 10.4)
        self.assertEqual(fighter.hits, 1)
        self.assertIsNone(fighter.pending)

    def test_beast_final_hit_requires_a_native_collision_during_the_ending(self):
        for busy in (False, True):
            with self.subTest(busy=busy):
                pad = Pad()
                fighter = BowFighter(pad, options(target="9b3e2eff", weak_index=17))
                fighter.pending = (10.0, 1, 21.0, "(+0.0, +0.0)")
                fighter.pending_eye = (17, 10)
                fighter.last_life = 1
                boss = b" E,9b3e2eff,0,0,-2500000,0,8"
                first = Sample.parse(line(1000000, enemy=b"Q,0,2,10,-1,0,20000" + boss))
                fighter.update(replace(first, busy=busy), 10.3)
                self.assertEqual(fighter.last_life, 0)
                self.assertEqual(fighter.hits, 0)
                self.assertIsNotNone(fighter.pending_eye)
                second = Sample.parse(line(1100000, enemy=b"Q,0,2,11,17,0,0" + boss))
                fighter.update(replace(second, busy=busy), 10.4)
                self.assertEqual(fighter.hits, 1)
                self.assertIsNone(fighter.pending_eye)
                self.assertNotIn(GUARD | FIRE, pad.commands)

    def test_beast_final_shot_expires_if_the_boss_is_removed_before_confirmation(self):
        fighter = BowFighter(Pad(), options(target="9b3e2eff", weak_index=17))
        fighter.pending = (10.0, 1, 21.0, "(+0.0, +0.0)")
        fighter.pending_eye = (17, 10)
        fighter.last_life = 0
        sample = Sample.parse(line(2900000, enemy=b"Q,0,4,10,-1,0,20000"))
        fighter.update(replace(sample, busy=True), 11.9)
        self.assertEqual(fighter.hits, 0)
        self.assertIsNone(fighter.pending_eye)

    def test_beast_pilot_keeps_its_flank_after_an_eye_closes(self):
        pad = Pad()
        motion = []
        pad.pad = lambda buttons, **kwargs: motion.append(kwargs)
        fighter = BowFighter(pad, options(target="9b3e2eff", weak_near=55.0, weak_index=0))
        state = b"Q,0,2 E,9b3e2eff,0,0,-5000000,8,8"
        fighter.update(Sample.parse(line(1000000, enemy=state)), 10.0)
        self.assertEqual(motion, [{"ms": 150}])

    def test_beast_flank_holds_a_reached_position_with_automatic_selection(self):
        pad = Pad()
        motion = []
        pad.pad = lambda buttons, **kwargs: motion.append(kwargs)
        fighter = BowFighter(pad, options(target="9b3e2eff", beast_flank=True, keep=(10.0, 20.0), fire_within=24.0))
        boss = b" E,9b3e2eff,0,0,-4500000,8,8"
        fighter.update(Sample.parse(line(1000000, enemy=b"Q,1,1 K,0,0,0,-150" + boss)), 10.0)
        self.assertTrue(fighter.flank_ready)
        fighter.update(Sample.parse(line(1100000, enemy=b"Q,0,2" + boss)), 10.1)
        self.assertEqual(motion[-1], {"ms": 150})

    def test_beast_flank_keeps_aim_during_small_shifts_and_rejects_bad_angles(self):
        body, eye = (0.0, 0.0, -45.0), (0.0, 0.0, -15.0)
        fighter = BowFighter(Pad(), options(keep=(10, 20), fire_within=24))
        fighter.beast_center = body
        sample = Sample.parse(line(1000000))
        target = Enemy(0x7EA00004, eye, 8, 8)
        self.assertEqual(fighter.place_for_beast_eye(sample, target, 10.0), (True, None))

        shifted = replace(sample, player=(4.5, 0.0, 0.0))
        self.assertEqual(fighter.place_for_beast_eye(shifted, target, 10.1), (True, None))

        # L'avance ne vaut que pour ce secteur deja atteint et un tir encore dans son angle.
        cold = BowFighter(Pad(), options(keep=(10, 20), fire_within=24))
        cold.beast_center = body
        self.assertFalse(cold.place_for_beast_eye(shifted, target, 10.1)[0])
        too_sideways = replace(sample, player=(5.0, 0.0, -3.0))
        self.assertFalse(fighter.place_for_beast_eye(too_sideways, target, 10.2)[0])

    def test_native_eyes_do_not_replace_another_selected_enemy(self):
        pad = Pad()
        fighter = BowFighter(pad, options(target="feedcafe"))
        sample = Sample.parse(line(1000000, enemy=b"Q,4,1 K,2,0,0,-250 E,feedcafe,0,0,-1800000,5,5"))
        fighter.update(sample, 10.0)
        self.assertIsNone(fighter.weak_key)
        self.assertTrue(fighter.drawn)
        fighter.cancel()
        self.assertIn(GUARD | FIRE, pad.commands)

    def test_beast_will_not_aim_at_its_body_when_telemetry_has_no_weak_points(self):
        pad = Pad()
        fighter = BowFighter(pad, options(target="9b3e2eff"))
        fighter.update(Sample.parse(line(1000000, enemy=b"E,9b3e2eff,0,0,-2500000,8,8")), 10.0)
        self.assertNotIn(GUARD | ZR, pad.commands)

    def test_beast_approaches_from_the_start_with_eyes_closed(self):
        pad = Pad()
        motion = []
        pad.pad = lambda buttons, **kwargs: motion.append((buttons, kwargs))
        fighter = BowFighter(pad, options(target="9b3e2eff", weak_near=45.0))
        fighter.update(Sample.parse(line(1000000, enemy=b"Q,0,0 E,9b3e2eff,0,0,-18000000,8,8")), 10.0)
        self.assertEqual(len(motion), 1)
        self.assertGreater(motion[0][1]["ly"], 0)
        self.assertEqual(fighter.shots, 0)

    def test_beast_uses_three_dimensional_range_even_at_close_horizontal_distance(self):
        pad = Pad()
        fighter = BowFighter(pad, options(target="9b3e2eff", fire_within=23.0, keep=(0.0, 40.0)))
        beast = b"Q,4,3 K,2,0,260,-50 E,9b3e2eff,0,0,-600000,8,8"
        fighter.update(Sample.parse(line(1000000, enemy=beast)), 10.0)
        self.assertFalse(fighter.drawn)
        self.assertNotIn(GUARD | ZR, pad.commands)

    def test_beast_orbit_switches_from_a_high_eye_when_a_lower_one_is_reachable(self):
        fighter = BowFighter(Pad(), options(target="9b3e2eff", orbit=45.0, fire_within=20.0, keep=(10.0, 18.0)))
        beast = b" E,9b3e2eff,0,0,-2600000,8,8"
        high_eye = b" K,5,0,185,-10"
        fighter.update(Sample.parse(line(1000000, enemy=b"Q,20,1" + high_eye + beast)), 10.0)
        self.assertEqual(fighter.weak_key, 0x7EA00005)
        fighter.update(Sample.parse(line(1100000, enemy=b"Q,820,2 K,11,220,60,-260" + high_eye + beast)), 10.1)
        self.assertEqual(fighter.weak_key, 0x7EA0000B)

    def test_beast_flank_goes_around_body_to_reach_the_other_side(self):
        plan = plan_flank((-30, 0, 0), (40, 10, 0), (0, 0, 0), 10, 20, 24, 0)
        self.assertIsNotNone(plan.move)
        self.assertGreater(abs(plan.move[1]), 10)
        self.assertGreater(plan.gap, 80)

    def test_beast_flank_goes_around_the_limb_far_from_the_body_center(self):
        plan = plan_flank((30, 0, 0), (43, 7, 0), (0, 0, 0), 11, 19, 24, 0)
        self.assertIsNotNone(plan.move)
        self.assertGreater(abs(plan.move[1]), 6)

    def test_beast_flank_exits_the_body_instead_of_aiming_under_it(self):
        pad = Pad()
        motion = []
        pad.pad = lambda buttons, **kwargs: motion.append((buttons, kwargs))
        fighter = BowFighter(pad, options(target="9b3e2eff", beast_flank=True, fire_within=24.0, keep=(10.0, 20.0)))
        sample = Sample.parse(line(1000000, enemy=b"Q,1,1 K,0,160,50,0 E,9b3e2eff,0,0,0,8,8"))
        fighter.update(sample, 10.0)
        self.assertFalse(fighter.drawn)
        self.assertEqual(len(motion), 1)
        self.assertGreater(motion[0][1]["lx"], 0)

    def test_beast_flank_selects_the_closer_firing_position(self):
        fighter = BowFighter(Pad(), options(target="9b3e2eff", beast_flank=True, fire_within=24.0, keep=(10.0, 20.0)))
        sample = Sample.parse(line(1000000, enemy=b"Q,9,1 K,0,50,5,0 K,3,-250,200,0 E,9b3e2eff,0,0,0,8,8",
                                   player=b"-1000000 0 0"))
        pick = fighter.weak_point(sample, sample.enemies[0])
        self.assertEqual(pick.key, 0x7EA00003)

    def test_beast_flank_stops_in_a_firing_position_and_checks_vertical_range(self):
        self.assertIsNone(plan_flank((55, 0, 0), (40, 10, 0), (0, 0, 0), 10, 20, 24, 0).move)
        self.assertIsNone(plan_flank((55, 0, 0), (40, 23, 0), (0, 0, 0), 10, 20, 24, 0))

    def test_eye_03_tries_the_closest_outer_position_first(self):
        # Premier releve de l'oeil 03, au sud de la Bete dans beast-03.
        pos = (-255.23182, 125.23086, 560.78234)
        eye = (-269.8, 140.2, 522.2)
        center = (-252.78807, 123.17726, 561.2904)
        sample = replace(Sample.parse(line(1000000)), player=pos)
        fighter = BowFighter(Pad(), options(keep=(12, 23), fire_within=27))
        fighter.beast_center = center
        target = Enemy(0x7EA00003, eye, 8, 8)
        fighter.place_for_beast_eye(sample, target, 10.0)
        self.assertEqual(fighter.flank_turns[0], -65)
        self.assertLess(plan_flank(pos, eye, center, 12, 23, 27, -65).gap,
                        plan_flank(pos, eye, center, 12, 23, 27, 0).gap)
        fighter.place_for_beast_eye(sample, replace(target, key=0x7EA00009), 11.0)
        self.assertEqual(fighter.flank_turns[0], -67)

    def test_eye_09_accepts_the_recorded_outer_firing_position(self):
        from beast_aim import preferred_turn

        player = (-308.28, 127.55, 525.79)
        eye = (-290.2, 137.4, 519.7)
        body = (-254.0, 123.2, 560.5)
        plan = plan_flank(player, eye, body, 12, 23, 24, preferred_turn(9))
        self.assertIsNone(plan.move)

    def test_beast_waits_for_a_recent_light_bow_report_in_each_aim_mode(self):
        for flank in (False, True):
            for crc, age, allowed in (("ad66ce4f", 0.2, False), ("e2275888", 3.0, False),
                                      ("e2275888", 0.2, True)):
                with self.subTest(flank=flank, crc=crc, age=age):
                    pad = Pad()
                    pad.carried = {1: {0: (crc, 11.0 - age)}}
                    fighter = BowFighter(pad, options(target="9b3e2eff", beast_flank=flank, steady=1,
                                                      fire_within=24.0, drop=0, keep=(10.0, 20.0)))
                    state = b"Q,1,1 K,0,0,0,-150 E,9b3e2eff,0,0,-4500000,8,8"
                    fighter.update(Sample.parse(line(1000000, enemy=state)), 10.0)
                    fighter.update(Sample.parse(line(1100000, enemy=state)), 11.0)
                    self.assertEqual(fighter.shots, int(allowed))
                    self.assertEqual(GUARD | FIRE in pad.commands, allowed)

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
