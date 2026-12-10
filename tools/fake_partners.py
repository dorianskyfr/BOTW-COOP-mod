"""Partenaires simules pour essayer l'affichage de 2 a 3 partenaires avec une seule instance du jeu.

Chaque faux joueur entre dans la session comme un plugin (VER, AUTH), attend la position d'un
joueur reel (MTX), puis tourne autour de lui en marchant, a 10 Hz, dans la meme scene. Le jeu
reel doit alors montrer un pantin par faux joueur (remote_actor, une place par partenaire).

Ce n'est pas une validation a plusieurs joueurs : les faux joueurs n'ont ni jeu, ni combat, ni
inventaire. Seuls l'affichage, les places, les departs et le ROSTER sont essayes.

Usage : python tools/fake_partners.py [--count 2] [--seconds 120] [--radius 4] [--port 47800]
                                      [--password MDP] [--leave-after S] [--anim N]
  --leave-after S : le premier faux joueur quitte la session apres S secondes (depart independant).
"""
import argparse
import hashlib
import math
import socket
import sys
import threading
import time

PROTOCOL_VERSION = 7


def digest(challenge, password):
    return hashlib.sha256(f"{challenge}:{password}".encode("utf-8")).hexdigest()


class FakePartner:
    def __init__(self, index, args, shared):
        self.index = index
        self.args = args
        self.shared = shared
        self.sock = socket.create_connection(("127.0.0.1", args.port), timeout=5)
        self.buf = b""
        hello = self.readline(5.0)
        if not hello.startswith("HELLO "):
            raise RuntimeError(f"faux joueur {index} : HELLO attendu, recu {hello!r}")
        parts = hello.split()
        self.pid = int(parts[1])
        challenge = parts[3] if len(parts) > 3 else ""
        self.send(f"VER {PROTOCOL_VERSION}")
        self.send(f"AUTH {digest(challenge, args.password or '')}")
        if args.hud:
            # Pseudonyme UTF-8 en hexadecimal, comme nickname_hex= du module.
            self.send("NICK " + f"Simulé {index + 1}".encode("utf-8").hex().upper())
        self.alive = True
        self.bomb_serial = 0
        self.bomb_logged = 0
        self.bomb_at = (0.0, 0.0, 0.0)
        self.shatter_logged = None
        self.ice_serial = 0
        self.ice_at = (0.0, 0.0, 0.0)

    def send(self, text):
        self.sock.sendall((text + "\n").encode("ascii"))

    def readline(self, seconds):
        end = time.time() + seconds
        while b"\n" not in self.buf and time.time() < end:
            self.sock.settimeout(max(0.01, end - time.time()))
            try:
                chunk = self.sock.recv(65536)
            except socket.timeout:
                break
            except OSError:  # liaison fermee par run() (depart)
                self.alive = False
                break
            if not chunk:
                self.alive = False
                break
            self.buf += chunk
        if b"\n" not in self.buf:
            return ""
        raw, self.buf = self.buf.split(b"\n", 1)
        return raw.decode("ascii", "replace")

    def reader(self):
        """Lit le relais : positions des joueurs reels (MTX d'un identifiant qui n'est pas un faux joueur)."""
        while self.alive:
            line = self.readline(0.5)
            if not line:
                continue
            parts = line.split()
            if parts[0] in ("WELCOME", "ROSTER", "FULL", "DENY", "BYE") and self.index == 0:
                print(f"[faux J{self.pid}] {line}", flush=True)
            if parts[0] == "FULL" or parts[0] == "DENY":
                self.alive = False
            if parts[0] == "GEAR" and len(parts) == 5 and int(parts[1]) == self.args.follow:
                with self.shared["lock"]:
                    self.shared["gear"] = " ".join(parts[2:5])
            # Armes du joueur reel : WPN <id> <emplacement> <crc> <12 valeurs dans le repere de Link>.
            if parts[0] == "WPN" and len(parts) == 16 and int(parts[1]) == self.args.follow:
                with self.shared["lock"]:
                    self.shared["weapons"][parts[2]] = " ".join(parts[2:])
            # Piliers de glace du joueur reel : ICE <id> <emplacement> <numero> <present> <12 valeurs> <scene>.
            if parts[0] == "ICE" and len(parts) == 18 and int(parts[1]) == self.args.follow:
                slot, serial, alive = int(parts[2]), int(parts[3]), parts[4] == "1"
                with self.shared["lock"]:
                    known = self.shared["real_ice"].get(slot)
                    if alive and (known is None or known[0] != serial):
                        self.shared["real_ice"][slot] = (serial, time.time())
                    elif not alive and known is not None and known[0] == serial:
                        del self.shared["real_ice"][slot]
            if parts[0] == "MTX" and len(parts) == 16:
                sender = int(parts[1])
                if sender not in self.shared["fakes"] and sender == self.args.follow:
                    with self.shared["lock"]:
                        self.shared["real"] = (sender, [float(v) for v in parts[2:14]], parts[15])

    def run(self, start, stop_at):
        threading.Thread(target=self.reader, daemon=True).start()
        sent = 0
        while self.alive and time.time() < stop_at:
            with self.shared["lock"]:
                real = self.shared["real"]
            if real is not None:
                _, m, stage = real
                count = self.args.count
                angle = (time.time() - start) * 0.35 + self.index * 2 * math.pi / count
                x = m[3] + self.args.radius * math.cos(angle)
                z = m[11] + self.args.radius * math.sin(angle)
                # Regard tangent au cercle (sens de la marche).
                yaw = angle + math.pi
                c, s = math.cos(yaw), math.sin(yaw)
                mtx = [c, 0.0, s, x, 0.0, 1.0, 0.0, m[7], -s, 0.0, c, z]
                fields = " ".join(f"{v:.4f}" for v in mtx)
                self.send(f"MTX {fields} {self.args.anim} {stage}")
                sent += 1
                # Armure : celle du joueur reel, une fois par seconde (comme le module).
                with self.shared["lock"]:
                    gear = self.shared["gear"]
                if self.args.gear and gear and sent % 10 == 5:
                    self.send(f"GEAR {gear}")
                # Armes : celles du joueur reel, a 10 Hz, dans le repere du faux joueur.
                if self.args.gear:
                    with self.shared["lock"]:
                        weapons = list(self.shared["weapons"].values())
                    for w in weapons:
                        self.send(f"WPN {w}")
                # Bombes simultanees : chacun une bombe ronde a 10 m du joueur reel (hors de portee du souffle),
                # tenue 5 s, explosee 1 s, puis rangee 2 s ; un nouveau numero a chaque cycle de 8 s.
                if self.args.bombs:
                    cycle, phase = divmod(time.time() - start, 8.0)
                    serial = int(cycle) + 1
                    if phase < 6.0:
                        if self.bomb_serial != serial:
                            self.bomb_serial = serial
                            self.bomb_at = (m[3] + 10.0 * math.cos(angle), m[7] + 2.0, m[11] + 10.0 * math.sin(angle))
                        bx, by, bz = self.bomb_at
                        exploded = 1 if phase >= 5.0 else 0
                        self.send(f"BOMB 0 1 {serial} 1 0 0 {bx:.3f} 0 1 0 {by:.3f} 0 0 1 {bz:.3f} {exploded} {stage}")
                        if exploded and not self.bomb_logged == serial:
                            self.bomb_logged = serial
                            print(f"[faux J{self.pid}] bombe n.{serial} explosee en ({bx:.1f}, {by:.1f}, {bz:.1f})", flush=True)
                    elif sent % 5 == 0:
                        self.send(f"BOMB 0 0 {serial} 1 0 0 0 0 1 0 0 0 0 1 0 0 {stage}")
                # Piliers de glace simultanes : chacun un pilier a 7 m du joueur reel, present 7 s puis absent 3 s,
                # nouveau numero a chaque cycle de 10 s.
                if self.args.ice:
                    cycle, phase = divmod(time.time() - start, 10.0)
                    serial = int(cycle) + 1
                    if self.ice_serial != serial:
                        self.ice_serial = serial
                        a = self.index * 2 * math.pi / count + 0.6
                        self.ice_at = (m[3] + 7.0 * math.cos(a), m[7], m[11] + 7.0 * math.sin(a))
                    ix, iy, iz = self.ice_at
                    alive = 1 if phase < 7.0 else 0
                    self.send(f"ICE 0 {serial} {alive} 1 0 0 {ix:.3f} 0 1 0 {iy:.3f} 0 0 1 {iz:.3f} {stage}")
                # Casse des piliers reels : chaque faux joueur demande, en meme temps que les autres, la casse de tout
                # pilier du joueur suivi present depuis --shatter secondes (demandes concurrentes, plusieurs emetteurs).
                if self.args.shatter > 0:
                    with self.shared["lock"]:
                        pillars = list(self.shared["real_ice"].items())
                    for slot, (serial, seen) in pillars:
                        age = time.time() - seen
                        if self.args.shatter <= age <= self.args.shatter + 1.0:
                            self.send(f"ICEX {self.args.follow} {slot} {serial} {stage}")
                            if self.shatter_logged != (slot, serial):
                                self.shatter_logged = (slot, serial)
                                print(f"[faux J{self.pid}] casse demandee : pilier n.{serial} (emplacement {slot})", flush=True)
                # Coeurs (quarts) une fois par seconde : plein, entame, a terre selon le rang.
                if self.args.hud and sent % 10 == 3:
                    life = (40, 13, 0)[self.index]
                    self.send(f"HP {life} 40")
                if sent % 100 == 1:
                    print(f"[faux J{self.pid}] MTX n.{sent} en ({x:.1f}, {m[7]:.1f}, {z:.1f}) scene {stage}", flush=True)
            time.sleep(0.1)
        self.close()

    def close(self):
        if self.alive:
            print(f"[faux J{self.pid}] depart", flush=True)
        self.alive = False
        try:
            self.sock.close()
        except OSError:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--count", type=int, default=2, choices=(1, 2, 3))
    parser.add_argument("--seconds", type=float, default=120.0)
    parser.add_argument("--radius", type=float, default=4.0)
    parser.add_argument("--port", type=int, default=47800)
    parser.add_argument("--password", default="")
    parser.add_argument("--leave-after", type=float, default=0.0)
    parser.add_argument("--anim", type=int, default=0, help="etat d'animation annonce (anim_state.hpp, 0 = au sol)")
    parser.add_argument("--follow", type=int, default=1, help="identifiant du joueur reel suivi (1 par defaut)")
    parser.add_argument("--gear", action="store_true", help="porter l'armure et les armes du joueur reel (GEAR, WPN)")
    parser.add_argument("--bombs", action="store_true", help="bombes simultanees de chaque faux joueur (BOMB, cycle de 8 s)")
    parser.add_argument("--ice", action="store_true", help="piliers de glace simultanes de chaque faux joueur (ICE, cycle de 10 s)")
    parser.add_argument("--shatter", type=float, default=0.0,
                        help="S > 0 : tous les faux joueurs demandent la casse (ICEX) des piliers du joueur suivi apres S secondes")
    parser.add_argument("--hud", action="store_true", help="pseudonyme (NICK) et coeurs (HP : plein, entame, a terre)")
    args = parser.parse_args()

    shared = {"lock": threading.Lock(), "real": None, "gear": None, "weapons": {}, "fakes": set(), "real_ice": {}}
    fakes = []
    for i in range(args.count):
        fake = FakePartner(i, args, shared)
        shared["fakes"].add(fake.pid)
        fakes.append(fake)
        print(f"faux joueur {i + 1} : identifiant {fake.pid}", flush=True)

    start = time.time()
    threads = []
    for i, fake in enumerate(fakes):
        stop_at = start + args.seconds
        if i == 0 and args.leave_after > 0:
            stop_at = start + args.leave_after
        t = threading.Thread(target=fake.run, args=(start, stop_at), daemon=True)
        t.start()
        threads.append(t)
    for t in threads:
        t.join()
    real = shared["real"]
    print(f"fin : joueur reel {'J%d' % real[0] if real else 'jamais vu'}", flush=True)
    return 0 if real else 1


if __name__ == "__main__":
    sys.exit(main())
