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
    parser.add_argument("--hud", action="store_true", help="pseudonyme (NICK) et coeurs (HP : plein, entame, a terre)")
    args = parser.parse_args()

    shared = {"lock": threading.Lock(), "real": None, "gear": None, "weapons": {}, "fakes": set()}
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
