"""Placement de developpement autour des yeux de la Bete du Fleau."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Flank:
    gap: float
    move: tuple[float, float] | None


def preferred_turn(index):
    # Oeil 09 : direction de tir de bete-reel-9877, relative au rayon corps-oeil.
    # Elle reste valable comme premier essai si la Bete change d'orientation.
    return -67 if index == 9 else 0


def around_disk(player, goal, center, clearance):
    """Prochain deplacement contournant un disque, ou None si le segment est libre."""
    dx, dz = player[0] - center[0], player[1] - center[1]
    move = (goal[0] - player[0], goal[1] - player[1])
    gap2 = move[0] ** 2 + move[1] ** 2
    distance = math.hypot(dx, dz)
    if distance < clearance:
        return (dx, dz) if distance >= 0.1 else move
    closest = max(0.0, min(1.0, -(dx * move[0] + dz * move[1]) / gap2))
    if math.hypot(dx + closest * move[0], dz + closest * move[1]) >= clearance:
        return None

    start = math.atan2(dz, dx)
    end = math.atan2(goal[1] - center[1], goal[0] - center[0])
    delta = math.remainder(end - start, math.tau)
    around = start + max(-0.55, min(0.55, delta))
    r = max(distance, clearance + 5.0)
    return r * math.cos(around) - dx, r * math.sin(around) - dz


def plan_flank(player, eye, body, near, far, shot_range, turn, *, settled=False):
    """Chercher un poste de tir exterieur dans la fenetre de portee.

    Le disque au sol est une estimation de l'encombrement. Sa position suit
    la Bete ; le bord du disque ne constitue pas un test de collision du jeu.
    """
    radial = (eye[0] - body[0], eye[2] - body[2])
    eye_radius = math.hypot(*radial)
    height = abs(eye[1] - player[1])
    if eye_radius < 2 or (shot_range > 0 and math.hypot(near, height) >= shot_range):
        return None

    heading = math.atan2(radial[1], radial[0]) + math.radians(turn)
    radius = (near + far) / 2
    if shot_range > 0:
        horizontal = math.sqrt((shot_range - height) * (shot_range + height))
        radius = min(radius, (near + horizontal) / 2)
    goal = (eye[0] + radius * math.cos(heading), eye[2] + radius * math.sin(heading))
    move = (goal[0] - player[0], goal[1] - player[2])
    gap = math.hypot(*move)
    in_range = shot_range <= 0 or math.dist(player, eye) < shot_range
    if in_range and gap <= 3.0:
        return Flank(gap, None)
    if in_range and settled and gap <= 6.0:
        # Laisser le pilote finir de viser depuis un poste atteint si l'oeil bouge un peu.
        dx, dz = player[0] - eye[0], player[2] - eye[2]
        flat = math.hypot(dx, dz)
        aligned = dx * math.cos(heading) + dz * math.sin(heading) >= flat * math.cos(math.radians(22))
        if near <= flat <= far and aligned:
            return Flank(gap, None)
    if gap < 0.1:
        return None

    # Le centre et les extremites peuvent chacun barrer le passage. Tester
    # aussi le pied de l'oeil : celui-ci peut se trouver a plus de 40 m du centre.
    ground = player[0], player[2]
    clearance = min(19.0, max(8.0, eye_radius * 0.7))
    bypass = around_disk(ground, goal, (body[0], body[2]), clearance)
    if bypass is None:
        limb_clearance = min(7.5, radius * 0.65)
        bypass = around_disk(ground, goal, (eye[0], eye[2]), limb_clearance)
    return Flank(gap, bypass if bypass is not None else move)
