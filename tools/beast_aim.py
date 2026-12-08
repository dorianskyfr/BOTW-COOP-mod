"""Placement de developpement autour des yeux de la Bete du Fleau."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Flank:
    gap: float
    move: tuple[float, float] | None


def plan_flank(player, eye, body, near, far, shot_range, turn):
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
    if gap <= 3.0 and (shot_range <= 0 or math.dist(player, eye) < shot_range):
        return Flank(gap, None)
    if gap < 0.1:
        return None

    # Les yeux proches du milieu du corps demandent un petit rayon local ;
    # un oeil sur une extremite ne doit pas faire grossir le disque sans borne.
    clearance = min(19.0, max(8.0, eye_radius * 0.7))
    dx, dz = player[0] - body[0], player[2] - body[2]
    distance = math.hypot(dx, dz)
    if distance < clearance:
        if distance < 0.1:
            return Flank(gap, move)
        return Flank(gap, (dx, dz))

    closest = max(0.0, min(1.0, -(dx * move[0] + dz * move[1]) / (gap * gap)))
    if math.hypot(dx + closest * move[0], dz + closest * move[1]) >= clearance:
        return Flank(gap, move)

    # La ligne vers le poste traverse le corps. Prendre un point intermediaire
    # sur le cote, puis recalculer la route au prochain releve.
    start = math.atan2(dz, dx)
    end = math.atan2(goal[1] - body[2], goal[0] - body[0])
    delta = math.remainder(end - start, math.tau)
    around = start + max(-0.55, min(0.55, delta))
    r = max(distance, clearance + 5.0)
    return Flank(gap, (r * math.cos(around) - dx, r * math.sin(around) - dz))
