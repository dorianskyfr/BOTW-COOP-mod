"""Releve en lecture seule de la Bete sur deux clients de developpement.

Lancer le relais local avec --ruta-telemetry, puis python tools/beast_trace.py.
Les temps bus_ms partagent l'horloge de l'hote et datent l'arrivee des echantillons.
Les horloges jeu_us ne sont comparables qu'entre echantillons d'une meme instance.
Une baisse de vie distante ne suffit pas a prouver un impact physique local.
"""

import argparse
import time

from combat_aim import BEAST_KEY
from pilot import Pilot
from ruta_aim import Sample


def beast_state(sample):
    enemy = next((enemy for enemy in sample.enemies if enemy.key == BEAST_KEY), None)
    if enemy is None or sample.weak_mask < 0 or len(sample.weak_damage_masks) != 2:
        return None
    active, remaining = sample.weak_damage_masks
    if active == 0xffffffff or remaining == 0xffffffff:
        return None
    return enemy.life, active, remaining, sample.weak_calls, sample.weak_last


def trace(port, duration, log_prefix):
    pilots = []
    previous = {}
    try:
        for seat in (1, 2):
            pilot = Pilot("127.0.0.1", port, f"{log_prefix}-j{seat}.log")
            pilots.append(pilot)
            pilot.target = seat
        start = time.monotonic()
        host_start_us = time.time_ns() // 1_000
        deadline = start + duration
        subscribe_at = start
        while time.monotonic() < deadline and all(p.alive for p in pilots):
            if time.monotonic() >= subscribe_at:
                # Le relais retire l'abonnement si le client jeu se deconnecte.
                for pilot in pilots:
                    pilot.subscribe_ruta()
                subscribe_at = time.monotonic() + 1.0
            batch = sorted((received, pilot.target, raw) for pilot in pilots
                           for received, raw in pilot.read_ruta(0.06))
            for received, seat, raw in batch:
                sample = Sample.parse(raw)
                if sample is None:
                    continue
                state = beast_state(sample)
                key = (sample.visit, sample.us, state)
                last = previous.get(seat)
                if last is not None and key[0] == last[0] and key[1] > last[1] and state == last[2]:
                    previous[seat] = key
                    continue
                previous[seat] = key
                elapsed = received - start
                stamp = (f"bus_ms={elapsed * 1000:.3f} host_us={host_start_us + round(elapsed * 1_000_000)} "
                         f"J{seat} visite={sample.visit} jeu_us={sample.us}")
                if state is None:
                    print(f"{stamp} etat indisponible", flush=True)
                    continue
                life, active, remaining, calls, index = state
                print(f"{stamp} pv={life} actifs={active:08x} restants={remaining:08x} "
                      f"collisions={calls} dernier={index}", flush=True)
    finally:
        for pilot in pilots:
            pilot.sock.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=47801)
    parser.add_argument("--duration", type=float, default=240)
    parser.add_argument("--log-prefix", default="build/runs/beast-trace")
    args = parser.parse_args()
    trace(args.port, args.duration, args.log_prefix)


if __name__ == "__main__":
    main()
