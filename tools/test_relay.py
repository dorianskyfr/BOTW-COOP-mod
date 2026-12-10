"""Essais automatiques du relais (tools/relay.py), sans le jeu.

Lance un relais sur un port local libre, y connecte de faux joueurs et verifie :
identifiants, retransmission des positions, memoire des drapeaux (doublons,
etat complet), horloge de session (joueur de reference, releve quand il part),
outil de pilotage hors numerotation, memoire relue apres redemarrage.

Usage : python tools/test_relay.py      (code de sortie 0 si tout passe)
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def read_versions():
    """Version du protocole cote relais et cote plugin (elles doivent etre egales)."""
    import re
    with open(os.path.join(HERE, "relay.py"), encoding="utf-8") as f:
        relay = int(re.search(r"^PROTOCOL_VERSION = (\d+)", f.read(), re.M).group(1))
    hpp = os.path.join(HERE, "..", "plugin", "overlay", "source", "program", "protocol.hpp")
    with open(hpp, encoding="utf-8") as f:
        plugin = int(re.search(r"constexpr int Version = (\d+);", f.read()).group(1))
    return relay, plugin


VERSION = read_versions()[0]


def digest(challenge, password):
    import hashlib
    return hashlib.sha256((challenge + password).encode("utf-8")).hexdigest()


class Fake:
    def __init__(self, port, version=VERSION, password=None, recvbuf=None):
        """Faux joueur ; version=None : plugin ancien qui n'annonce pas de version.
        password : repond au defi de HELLO avec ce mot de passe (None : ne repond pas)."""
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        if recvbuf is not None:
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, recvbuf)
        self.buf = b""
        self.lines = []
        self.hello = self.expect("HELLO")
        self.pid = int(self.hello.split()[1])
        self.challenge = self.hello.split()[3] if len(self.hello.split()) > 3 else ""
        if version is not None:
            self.send(f"VER {version}")
        if password is not None:
            self.send(f"AUTH {digest(self.challenge, password)}")

    def send(self, text):
        self.sock.sendall((text + "\n").encode("ascii"))

    def pump(self, seconds=0.6):
        """Lit ce qui arrive pendant `seconds`."""
        end = time.time() + seconds
        while time.time() < end:
            self.sock.settimeout(max(0.01, end - time.time()))
            try:
                chunk = self.sock.recv(65536)
            except socket.timeout:
                break
            if not chunk:
                break
            self.buf += chunk
            while b"\n" in self.buf:
                raw, self.buf = self.buf.split(b"\n", 1)
                self.lines.append(raw.decode("ascii"))

    def expect(self, prefix, seconds=3.0):
        end = time.time() + seconds
        while time.time() < end:
            for i, line in enumerate(self.lines):
                if line.startswith(prefix):
                    return self.lines.pop(i)
            self.pump(0.1)
        raise AssertionError(f"ligne '{prefix}...' non recue ; recu : {self.lines}")

    def take(self, prefix):
        got = [l for l in self.lines if l.startswith(prefix)]
        self.lines = [l for l in self.lines if not l.startswith(prefix)]
        return got

    def closed(self, seconds=2.0):
        """Vrai si le relais a ferme la liaison (les lignes recues restent dans self.lines)."""
        end = time.time() + seconds
        while time.time() < end:
            self.sock.settimeout(max(0.01, end - time.time()))
            try:
                chunk = self.sock.recv(65536)
            except socket.timeout:
                return False
            except OSError:
                return True
            if not chunk:
                return True
            self.buf += chunk
            while b"\n" in self.buf:
                raw, self.buf = self.buf.split(b"\n", 1)
                self.lines.append(raw.decode("ascii"))
        return False

    def close(self):
        self.sock.close()


def start_relay(port, state, *extra, limits=None, accept_error=False, shutdown_stdin=False, relay_default=False):
    """relay_default : garder le nombre de places par defaut du relais (2). Sinon, sans --max-players explicite,
    les essais historiques (souvent trois faux joueurs) tournent avec 4 places."""
    if not relay_default and "--max-players" not in extra:
        extra = extra + ("--max-players", "4")
    command = [sys.executable, "-u"]
    if limits is not None or accept_error:
        # Bornes reduites dans le processus d'essai seulement, sans option publique supplementaire.
        setup = "import runpy, sys\nns = runpy.run_path(sys.argv.pop(1))\n"
        if limits is not None:
            setup += f"ns['main'].__globals__.update({limits!r})\n"
        if accept_error:
            setup += ("import socket\n"
                      "class FlakySocket(socket.socket):\n"
                      "    failed = False\n"
                      "    def accept(self):\n"
                      "        if not FlakySocket.failed:\n"
                      "            FlakySocket.failed = True\n"
                      "            raise OSError('accept simule')\n"
                      "        return super().accept()\n"
                      "socket.socket = FlakySocket\n")
        command += ["-c", setup + "ns['main']()"]
    command += [os.path.join(HERE, "relay.py"), "--port", str(port)]
    if state is not None:
        command += ["--state", state]
    command.extend(extra)
    env = dict(os.environ, BOTW_COOP_SHUTDOWN_STDIN="1") if shutdown_stdin else None
    proc = subprocess.Popen(command, env=env, stdin=subprocess.PIPE if shutdown_stdin else None,
                            stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    deadline = time.monotonic() + 8.0
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"le relais s'est arrete au demarrage (code {proc.returncode})")
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2) as probe:
                # Le port ecoute avant la lecture de l'etat et l'ouverture SQLite.
                # Attendre HELLO, puis la fermeture cote relais qui libere notre rang.
                probe.settimeout(max(0.1, deadline - time.monotonic()))
                with probe.makefile("rb") as stream:
                    if stream.readline(128).startswith(b"HELLO "):
                        probe.shutdown(socket.SHUT_WR)
                        if stream.read(1) == b"":
                            return proc
        except OSError:
            pass
        time.sleep(0.1)
    proc.kill()
    proc.wait()
    raise RuntimeError("le relais ne repond pas au demarrage")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


MTX_MATRIX = "MTX 1 0 0 10 0 1 0 20 0 0 1 30"
MTX = f"{MTX_MATRIX} 0 MainField"


def rejected(port):
    """Une connexion en trop est fermee sans meme recevoir HELLO."""
    with socket.create_connection(("127.0.0.1", port), timeout=2) as sock:
        try:
            return sock.recv(1) == b""
        except socket.timeout:
            return False
        except ConnectionResetError:
            return True


def robustness_tests(tmp, check):
    # Huit clients muets occupent deja les huit places de leur adresse IP.
    for name, limits, count in (("par IP", None, 8), ("total", {"MAX_CLIENTS": 3}, 3)):
        port = free_port()
        relay = start_relay(port, os.path.join(tmp, "connections.json"), limits=limits, accept_error=limits is not None)
        peers = []
        try:
            time.sleep(0.3)
            peers = [Fake(port, version=None) for _ in range(count)]
            if limits is not None:
                check("OSError transitoire dans accept sans arreter le relais", relay.poll() is None)
            check(f"plafond de connexions {name}, meme avant authentification", rejected(port))
            peers.pop().close()
            time.sleep(0.2)
            peers.append(Fake(port))
            check(f"place liberee apres le plafond {name}", peers[-1].hello.startswith("HELLO ") and relay.poll() is None)
        finally:
            for peer in peers:
                peer.close()
            relay.kill()
            relay.wait()

    # Le delai court depuis accept(), pas depuis la derniere ligne recue.
    for password in ("", "secret"):
        port = free_port()
        relay = start_relay(port, os.path.join(tmp, "timeout.json"), "--password", password,
                            "--handshake-timeout", "1.2")
        peers = []
        try:
            time.sleep(0.3)
            t0 = time.monotonic()
            silent = Fake(port, version=None)
            peers.append(silent)
            cut = silent.closed(2.5)
            check(f"connexion muette fermee apres le delai (mot de passe : {bool(password)})",
                  cut and 1.0 <= time.monotonic() - t0 < 2.5)
            if password:
                partial = Fake(port)
                peers.append(partial)
                # VER seul ne suffit pas et sa repetition ne prolonge pas l'entree.
                time.sleep(0.6)
                partial.send(f"VER {VERSION}")
                check("VER sans AUTH ferme sans renouveler le delai", partial.closed(0.9))
                auth_only = Fake(port, version=None, password=password)
                peers.append(auth_only)
                auth_only.expect("WELCOME")
                check("AUTH sans VER ni PILOT ne termine pas l'entree", auth_only.closed(2.0))
            game = Fake(port, password=password or None)
            peers.append(game)
            pilot = Fake(port, version=None, password=password or None)
            peers.append(pilot)
            pilot.send("PILOT")
            check(f"jeu entre conserve apres le delai (mot de passe : {bool(password)})", not game.closed(1.5))
            check(f"PILOT entre conserve apres le delai (mot de passe : {bool(password)})", not pilot.closed(0.1))
            pilot.send(f"PAD {game.pid} 1 0 0 200")
            check("relais utilisable apres expiration des entrees incompletes", game.expect("PAD").split()[2:] == ["1", "0", "0", "200"])
        finally:
            for peer in peers:
                peer.close()
            relay.kill()
            relay.wait()

    # Un receveur cesse de lire ; l'autre doit recevoir tous les paquets, dans l'ordre.
    port = free_port()
    output_log = os.path.join(tmp, "output.log")
    relay = start_relay(port, os.path.join(tmp, "output.json"), "--log", output_log)
    peers = []
    try:
        time.sleep(0.3)
        a, b, slow = Fake(port), Fake(port), Fake(port, recvbuf=1024)
        peers = [a, b, slow]
        for peer in (b, slow):
            peer.send("STATE")
            peer.expect("STATEEND")
        a.sock.settimeout(3.0)
        # Lignes proches de MAX_LINE : assez d'octets pour saturer aussi les tampons TCP.
        matrix = "MTX " + " ".join(["1." + "0" * 26] * 12)
        batch = "".join(f"{matrix} {i} MainField\n" for i in range(256))
        expected = [f"MTX {a.pid} {matrix[4:]} {i} MainField" for i in range(256)]
        ordered = True
        dropped = False
        for i in range(256):
            a.sock.sendall((batch + f"ACT {i}\n").encode("ascii"))
            marker = b.expect("ACT", 3.0)
            received = b.take("MTX")
            ordered = ordered and marker == f"ACT {a.pid} {i}" and received == expected
            if f"BYE {slow.pid}" in b.take("BYE"):
                dropped = True
                break
        check("un client qui ne lit plus ne bloque pas l'autre joueur", ordered)
        with open(output_log, encoding="utf-8") as f:
            log = f.read()
        check("client lent deconnecte quand sa file depasse 1 Mio", dropped and "file d'envoi superieure a 1048576 octets" in log)
        a.send(MTX)
        check("relais toujours actif apres drop pendant une diffusion", b.expect("MTX") == f"MTX {a.pid} {MTX[4:]}")
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()

    # Un fichier ecrit par une ancienne version ne doit pas contourner les bornes.
    port = free_port()
    loaded_state = os.path.join(tmp, "loaded_bound.json")
    with open(loaded_state, "w", encoding="utf-8") as f:
        json.dump({"flags": [f"{i:08x}" for i in range(12)],
                   "moon_flags": [f"{i:08x}" for i in range(12)]}, f)
    relay = start_relay(port, loaded_state, limits={"MAX_FLAGS": 8, "MAX_MOON_FLAGS": 8})
    peers = []
    try:
        time.sleep(0.3)
        b = Fake(port)
        peers = [b]
        b.send("STATE")
        end = b.expect("STATEEND")
        check("memoires relues sur disque egalement bornees", end == "STATEEND 16"
              and len(b.take("FLAG ")) == 8 and len(b.take("FLAGR")) == 8)
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()

    # Morts des Fleaux du chateau : retransmises en direct, ni gardees ni rejouees apres un chargement (NOTES 6.90).
    port = free_port()
    session_state = os.path.join(tmp, "session_flags.json")
    with open(session_state, "w", encoding="utf-8") as f:
        json.dump({"flags": ["9f4122f3", "00000abc"], "moon_flags": []}, f)
    relay = start_relay(port, session_state)
    peers = []
    try:
        time.sleep(0.3)
        a, b = Fake(port), Fake(port)
        peers = [a, b]
        for peer in (a, b):
            peer.send("STATE")
            peer.expect("STATEEND")
            peer.take("FLAG")   # etat complet deja lu
        a.send("FLAG 2b707a3c 1")
        live = b.expect("FLAG")
        a.send("FLAG 00000def 1")
        b.expect("FLAG")
        c = Fake(port)
        peers.append(c)
        c.send("STATE")
        end = c.expect("STATEEND")
        replayed = c.take("FLAG ")
        check("mort d'un Fleau du chateau retransmise en direct", "2b707a3c" in live)
        check("mort d'un Fleau du chateau ni gardee ni rejouee au chargement",
              end == "STATEEND 2" and not any("2b707a3c" in l or "9f4122f3" in l for l in replayed)
              and any("00000def" in l for l in replayed))
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()

    # La file de --lag est soumise a la meme borne, avant que ses lignes soient exigibles.
    port = free_port()
    relay = start_relay(port, os.path.join(tmp, "lag_bound.json"), "--lag", "1000", limits={"MAX_OUTPUT": 1024})
    peers = []
    try:
        time.sleep(0.3)
        a, b = Fake(port), Fake(port)
        peers = [a, b]
        b.send("STATE")
        b.expect("STATEEND")
        a.sock.sendall(("PAD 2 1 0 0 200\n" * 100).encode("ascii"))
        check("file d'envoi retardee egalement bornee", b.closed(2.0))
        check("drop dans la file retardee annonce sans arreter le relais", a.expect("BYE", 3.0) == f"BYE {b.pid}" and relay.poll() is None)
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()

    # Petites bornes pour verifier debordements, mises a jour et journal unique sans inondation.
    port = free_port()
    memory_log = os.path.join(tmp, "memory.log")
    relay = start_relay(port, os.path.join(tmp, "memory.json"), "--log", memory_log,
                        limits={"MAX_FLAGS": 8, "MAX_MOON_FLAGS": 8, "MAX_LIVES": 8})
    peers = []
    try:
        time.sleep(0.3)
        a, b = Fake(port), Fake(port)
        peers = [a, b]
        a.send(MTX)
        b.send(MTX)
        b.send("STATE")
        b.expect("STATEEND")
        for kind in ("FLAG", "FLAGR", "LIFE"):
            a.sock.sendall("".join(f"{kind} {i:08x} 1\n" for i in range(12)).encode("ascii"))
            a.send("ACT 1")
            b.expect("ACT")
            suffix = " MainField" if kind == "LIFE" else ""
            check(f"memoire {kind} bornee, surplus non retransmis",
                  b.take(kind + " ") == [f"{kind} {a.pid} {i:08x} 1{suffix}" for i in range(8)])
        a.send("LIFE 00000000 3")
        check("vie deja connue encore modifiable a la borne", b.expect("LIFE") == f"LIFE {a.pid} 00000000 3 MainField")
        b.send("STATE")
        end = b.expect("STATEEND")
        check("etat complet respecte les trois bornes", end == "STATEEND 16" and len(b.take("FLAG ")) == 8
              and len(b.take("FLAGR")) == 8 and len(b.take("LIFE")) == 8)
        a.send("FLAGR 00000000 0")
        a.send("FLAGR 00000010 1")
        a.send("LIFE 00000010 5")
        check("place recuperable dans les drapeaux de lune de sang", b.expect("FLAGR") == f"FLAGR {a.pid} 00000010 1")
        check("vies reutilisables apres lune de sang", b.expect("LIFE") == f"LIFE {a.pid} 00000010 5 MainField")
        with open(memory_log, encoding="utf-8") as f:
            log = f.read()
        check("chaque borne de memoire journalisee une seule fois",
              all(log.count(f"borne de memoire atteinte : {name} (8)") == 1 for name in ("flags", "moon_flags", "lives")))
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()


def resume_tests(tmp, check):
    port = free_port()
    relay = start_relay(port, None, limits={"STATE_BATCH": 2, "STATE_INTERVAL": 1.0})
    peers = []
    try:
        a = Fake(port)
        b = Fake(port)
        peers.extend((a, b))
        a.send(MTX + "\nFLAG 00000001 1\nFLAG 00000002 1\nFLAGR 09ac3cb2 1\nLIFE 52859ed1 8\nLIFE 52859ed2 20\nTIME 50.0 0 0")
        b.expect("TIME")  # le relais a traite tous les etats initiaux avant la coupure
        b.close()
        a.expect(f"BYE {b.pid}")
        b = Fake(port)
        peers.append(b)
        b.send(MTX + "\nSTATE")
        first = b.expect("FLAG ")  # premier lot de deux drapeaux permanents, avant FLAGR et LIFE
        a.send(MTX + "\nFLAGR 09ac3cb2 0\nLIFE 52859ed2 7\nTIME 55.0 0 0\nPOS 1 2 3")
        marker = b.expect("POS ")
        end = b.expect("STATEEND")
        check("STATE en cours a la reconnexion : la remise a zero est prise en compte",
              (first, marker, end) == ("FLAG 0 00000001 1", f"POS {a.pid} 1 2 3", "STATEEND 2")
              and not b.take("FLAGR "), str(b.lines))
        lives = b.take("LIFE ")
        check("STATE en cours : les vies effacees disparaissent et les nouvelles remplacent les anciennes",
              lives == [f"LIFE {a.pid} 52859ed2 7 MainField", "LIFE 0 52859ed2 7 MainField"], str(lives))
        times = b.take("TIME ")
        check("STATE en cours : l'horloge de session ne recule pas au dernier lot",
              times == ["TIME 0 55.0 0 0", "TIME 0 55.0 0 0"], str(times))
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()

    state = os.path.join(tmp, "shutdown.json")
    port = free_port()
    # Aucune sauvegarde periodique pendant cet essai : seule la fermeture peut ecrire.
    relay = start_relay(port, state, limits={"STATE_SAVE_TICKS": 10**9}, shutdown_stdin=True)
    peers = []
    try:
        a = Fake(port)
        b = Fake(port)
        peers.extend((a, b))
        a.send("FLAG 5ead8888 1\nTIME 120.5 3 0")
        flag = b.expect("FLAG ")
        b.expect("TIME ")
        check("dernier drapeau diffuse avant l'arret et pas encore ecrit",
              flag == f"FLAG {a.pid} 5ead8888 1" and not os.path.exists(state), flag)
        relay.stdin.write(b"SHUTDOWN\r\n")
        relay.stdin.flush()
        check("SHUTDOWN termine le relais apres remplacement du fichier d'etat",
              relay.wait(timeout=5) == 0 and os.path.exists(state) and not os.path.exists(state + ".tmp"))
    finally:
        for peer in peers:
            peer.close()
        relay.stdin.close()
        if relay.poll() is None:
            relay.kill()
            relay.wait()

    port = free_port()
    relay = start_relay(port, state)
    try:
        b = Fake(port)
        try:
            b.send("STATE")
            restored = (b.expect("FLAG "), b.expect("TIME "), b.expect("STATEEND"))
            check("dernier drapeau et heure retrouves apres l'arret coopératif",
                  restored == ("FLAG 0 5ead8888 1", "TIME 0 120.5 3 -1", "STATEEND 1"), str(restored))
        finally:
            b.close()
    finally:
        relay.kill()
        relay.wait()


def life_scene_tests(check):
    port = free_port()
    relay = start_relay(port, None)
    peers = []
    try:
        a, b = Fake(port), Fake(port)
        peers.extend((a, b))
        first = f"{MTX_MATRIX} 0 CDungeon/Dungeon036"
        second = f"{MTX_MATRIX} 0 CDungeon/Dungeon061"
        a.send(first)
        b.send(second)
        a.expect(f"MTX {b.pid} ")

        a.send("LIFE 52859ed1 8\nFLAG 00123456 1")
        b.expect("FLAG ")
        check("PV directs isoles pour un meme identifiant dans deux cartes", not b.take("LIFE "))

        b.send("LIFE 52859ed1 3\nSTATE")
        flag = b.expect("FLAG ")
        b.expect("STATEEND")
        lives = b.take("LIFE ")
        check("STATE garde les PV de la carte courante et le drapeau global",
              lives == ["LIFE 0 52859ed1 3 CDungeon/Dungeon061"] and flag == "FLAG 0 00123456 1", str(lives))

        b.send(first + "\nSTATE")
        b.expect("STATEEND")
        lives = b.take("LIFE ")
        check("STATE apres changement de carte retrouve ses propres PV",
              lives == ["LIFE 0 52859ed1 8 CDungeon/Dungeon036"], str(lives))
        a.send(first + "\nLIFE 52859ed1 6\nHP 9 16")
        b.expect("HP ")
        lives = b.take("LIFE ")
        check("PV directs partages avec leur carte apres le retour",
              lives == [f"LIFE {a.pid} 52859ed1 6 CDungeon/Dungeon036"], str(lives))

        b.close()
        a.expect(f"BYE {b.pid}")
        b = Fake(port)
        peers.append(b)
        b.send("LIFE 52859ed1 1\nSTATE")
        flag = b.expect("FLAG ")
        b.expect("STATEEND")
        lives = b.take("LIFE ")
        check("reconnexion sans pose : progression globale, aucun PV", not lives and flag == "FLAG 0 00123456 1", str(lives))
        b.send(first + "\nSTATE")
        b.expect("STATEEND")
        lives = b.take("LIFE ")
        check("reconnexion dans la carte : rattrapage des PV sans annonce de la nouvelle connexion",
              lives == ["LIFE 0 52859ed1 6 CDungeon/Dungeon036"], str(lives))

        a.send(MTX)
        b.send(MTX)
        a.expect(f"MTX {b.pid} {MTX[4:]}")
        a.send("LIFE f0201e89 1000\nLIFE f0201e89 0\nLIFE 9b3e2eff 0\nHP 8 16")
        b.expect(f"HP {a.pid} ")
        lives = b.take("LIFE ")
        check("les PV des boss finaux sont transmis pendant le combat",
              lives == [f"LIFE {a.pid} {enemy} MainField" for enemy in ("f0201e89 1000", "f0201e89 0", "9b3e2eff 0")],
              str(lives))
        b.send("STATE")
        b.expect("STATEEND")
        check("la fin d'un boss ne revient pas avec STATE apres rechargement dans la meme carte", not b.take("LIFE "))

        c = Fake(port)
        peers.append(c)
        c.send(f"{MTX}\nSTATE")
        c.expect("STATEEND")
        check("un joueur arrivant apres le combat ne recoit pas ses PV ni sa mort", not c.take("LIFE "))
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()


def endurance_tests(check):
    """Session longue et coupure brutale : etat coherent, cartes respectees, relais toujours reactif."""
    import struct
    port = free_port()
    relay = start_relay(port, None)
    peers = []
    try:
        a, b = Fake(port), Fake(port)
        peers.extend((a, b))
        home = "CDungeon/Dungeon036"
        b.send(f"{MTX_MATRIX} 0 {home}")
        maps = ["MainField", home, "CDungeon/Dungeon061", "CDungeon/Dungeon073", home]
        flags = [f"{0x00100000 + i:08x}" for i in range(20)]
        received_life = []
        sent = 0
        for i in range(3000):
            here = maps[(i // 100) % len(maps)]
            lines = [f"{MTX_MATRIX} 0 {here}", f"LIFE {0x52800000 + i % 50:08x} {1 + i % 30}"]
            if i % 7 == 0:
                lines.append(f"FLAG {flags[i % len(flags)]} 1")
            a.send("\n".join(lines))
            sent += len(lines)
            if i % 100 == 99:
                b.pump(0.05)
                received_life += b.take("LIFE ")
                b.lines.clear()
        b.pump(0.5)
        received_life += b.take("LIFE ")
        wrong = [l for l in received_life if l.split()[-1] != home]
        check("session longue : aucune annonce LIFE d'une autre carte livree au joueur reste en place",
              not wrong and len(received_life) > 0, f"{len(received_life)} recues, {len(wrong)} hors carte")
        b.lines.clear()
        t0 = time.time()
        b.send("STATE")
        b.expect("STATEEND", seconds=5.0)
        delay = time.time() - t0
        got_flags = {l.split()[2] for l in b.take("FLAG ")}
        lives = b.take("LIFE ")
        check("session longue : STATE repond vite apres plus de 7000 lignes", delay < 2.0, f"{delay:.2f} s, {sent} lignes")
        check("session longue : STATE rend exactement les 20 drapeaux globaux",
              got_flags == set(flags), f"{len(got_flags)} drapeaux")
        check("session longue : STATE ne rend que les PV de la carte courante, au plus un par ennemi",
              all(l.split()[-1] == home for l in lives) and len(lives) == len({l.split()[2] for l in lives}) <= 50,
              f"{len(lives)} PV")

        # Coupure brutale au milieu d'une ligne (RST), puis reconnexion.
        a.sock.sendall(b"LIFE 52859e")
        a.sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        old = a.pid
        a.close()
        b.expect(f"BYE {old}")
        b.pump(0.3)
        check("coupure en pleine ligne : la ligne incomplete n'est pas relayee",
              not [l for l in b.lines if "52859e" in l.split()[2:3]], str(b.lines[-3:]))
        a = Fake(port)
        peers.append(a)
        a.send(f"{MTX_MATRIX} 0 {home}\nSTATE")
        a.expect("STATEEND")
        again = {l.split()[2] for l in a.take("FLAG ")}
        check("coupure en pleine ligne : la reconnexion retrouve la progression globale", again == set(flags), str(len(again)))
        check("coupure en pleine ligne : le relais reste en vie", relay.poll() is None)
    finally:
        for peer in peers:
            try:
                peer.close()
            except OSError:
                pass
        relay.kill()
        relay.wait()


def ruta_telemetry_tests(check):
    port = free_port()
    relay = start_relay(port, None, "--ruta-telemetry")
    peers = []
    try:
        game, other, pilot = (Fake(port) for _ in range(3))
        peers.extend((game, other, pilot))
        pilot.send(f"PILOT\nRUTASUB {game.pid}")
        start = game.expect("RUTASTART", seconds=1)
        observation = "1000000 5 1 " + "1234567890 " * 56 + "0"
        game.send(f"RUTA {observation}")
        got = pilot.expect("RUTA ", seconds=1)
        game.send("HP 12 16")
        other.expect("HP ")
        check("seul le pilote abonne recoit une observation Ruta", start == "RUTASTART"
              and got == f"RUTA {game.pid} {observation}" and not other.take("RUTA "))
        pilot.send("RUTA 1000001 5 1\nPAD 0 1 0 0 240")
        game.expect("PAD ")
        check("les pilotes ne publient pas d'observations Ruta", not game.take("RUTA "))
        pilot.close()
        check("arret des observations au depart du dernier abonne", game.expect("RUTASTOP", seconds=1) == "RUTASTOP")
        pilot = Fake(port)
        peers.append(pilot)
        pilot.send(f"PILOT\nRUTASUB {game.pid}")
        game.expect("RUTASTART", seconds=1)
        game.close()
        other.expect(f"BYE {game.pid}")
        replacement = Fake(port)
        peers.append(replacement)
        replacement.send(f"RUTA {observation}\nHP 12 16")
        other.expect("HP ")
        replacement.pump(0.1)
        pilot.pump(0.1)
        check("un abonnement Ruta ne survit pas a la reutilisation d'un identifiant",
              replacement.pid == game.pid and not replacement.take("RUTASTART") and not pilot.take("RUTA "))
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()


def ruta_release_tests(tmp, check):
    # La distribution copie relay.py sans les outils de développement.
    with tempfile.TemporaryDirectory(dir=tmp) as release:
        with open(os.path.join(HERE, "relay.py"), "rb") as source:
            path = os.path.join(release, "relay.py")
            with open(path, "wb") as relay:
                relay.write(source.read())
        result = subprocess.run([sys.executable, path, "--ruta-telemetry"],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3)
        check("le relais distribue refuse l'option de telemetrie Ruta",
              result.returncode == 2 and b"--ruta-telemetry" in result.stderr)


def nickname_tests(check):
    port = free_port()
    relay = start_relay(port, None)
    peers = []
    try:
        giver, receiver = Fake(port, password=""), Fake(port, password="")
        peers.extend((giver, receiver))
        giver.expect("WELCOME")
        receiver.expect("WELCOME")
        token = "Éclat d’eau".encode("utf-8").hex()
        giver.send(f"NICK {token.upper()}")
        expected = f"NICK {giver.pid} {token}"
        check("pseudonyme UTF-8 transmis avec le protocole v7", receiver.expect("NICK ") == expected)

        receiver.close()
        giver.expect("BYE ")
        receiver = Fake(port, password="")
        peers.append(receiver)
        receiver.expect("WELCOME")
        check("pseudonyme transmis après l'arrivée tardive", receiver.expect("NICK ") == expected)

        next_token = "Nayru".encode().hex()
        giver.send(f"NICK ff\nNICK 410a42\nNICK {'61' * 25}\nNICK {next_token}")
        check("pseudonymes UTF-8 invalides, contrôles et noms trop longs rejetés",
              receiver.expect("NICK ") == f"NICK {giver.pid} {next_token}")

        giver.close()
        receiver.expect("BYE ")
        replacement = Fake(port, password="")
        peers.append(replacement)
        replacement.expect("WELCOME")
        receiver.pump(0.3)
        check("pseudonyme effacé quand son identifiant de session est réutilisé",
              replacement.pid == giver.pid and not receiver.take("NICK "))
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()


def player_limit_tests(check):
    """Sessions de 2, 3 et 4 joueurs : place refusee au-dela, outils de diagnostic hors compte, ROSTER."""
    for limit in (2, 3, 4):
        port = free_port()
        relay = start_relay(port, None, "--max-players", str(limit))
        peers = []
        try:
            for _ in range(limit):
                peers.append(Fake(port))
                time.sleep(0.05)
            ids = [p.pid for p in peers]
            last = peers[-1].expect(f"ROSTER {limit} ")
            check(f"{limit} joueurs : identifiants 1..{limit} et ROSTER complet",
                  ids == list(range(1, limit + 1)) and last == f"ROSTER {limit} " + " ".join(map(str, ids)), f"{ids} {last}")
            for p in peers:  # ROSTER intermediaires recus pendant les arrivees
                p.pump(0.2)
                p.take("ROSTER ")
            pilot = Fake(port, version=None)
            pilot.send("PILOT")
            line = pilot.expect("ROSTER ")
            check(f"{limit} joueurs : un outil de diagnostic recoit les membres en entrant",
                  line == f"ROSTER {limit} " + " ".join(map(str, ids)), line)
            extra = Fake(port)
            refused = extra.closed()
            check(f"{limit} joueurs : un joueur de plus recoit FULL {limit} et la liaison est fermee",
                  refused and f"FULL {limit}" in extra.lines, str(extra.lines))
            check(f"{limit} joueurs : le pilote reste connecte hors compte des places", not pilot.closed(0.3))
            for p in peers:
                p.pump(0.3)
            check(f"{limit} joueurs : le joueur refuse n'est annonce ni par BYE ni par ROSTER",
                  not any(p.take("BYE ") for p in peers)
                  and all(l == "ROSTER " + str(limit) + " " + " ".join(map(str, ids)) for p in peers for l in p.take("ROSTER ")))
            owner, *senders = peers
            for peer in peers:
                peer.send(MTX)
                for other in peers:
                    if other is not peer:
                        other.expect(f"MTX {peer.pid} ")
            for sender in senders:
                sender.send(f"ICE 0 1 1 1 0 0 {sender.pid} 0 1 0 6 0 0 1 0 MainField")
                sender.send(f"ICEX {owner.pid} 0 1 MainField")
                sender.send("HP 12 16")
            ice = [owner.expect(f"ICE {sender.pid} ") for sender in senders]
            check(f"{limit} joueurs : l'emplacement et le numéro du pilier sont indépendants par émetteur",
                  all(row.split()[2:7] == ["0", "1", "1", "1", "0"] and int(row.split()[8]) == sender.pid
                      for sender, row in zip(senders, ice)), str(ice))
            shatters = [owner.expect(f"ICEX {sender.pid} ") for sender in senders]
            for sender in senders:
                for other in senders:
                    if other is not sender:
                        other.expect(f"HP {sender.pid} ")
            check(f"{limit} joueurs : les demandes de casse concurrentes ciblent uniquement le propriétaire",
                  all(row == f"ICEX {sender.pid} {owner.pid} 0 1 MainField" for sender, row in zip(senders, shatters))
                  and not any(sender.take("ICEX ") for sender in senders), str(shatters))
            # Depart d'un joueur au milieu : les autres restent, la place se libere et se reprend.
            gone = peers.pop(len(peers) // 2)
            gone.close()
            survivors = [p.pid for p in peers]
            rosters = [p.expect("ROSTER ") for p in peers]
            check(f"{limit} joueurs : depart d'un joueur, ROSTER des restants sans lui",
                  all(r == f"ROSTER {limit} " + " ".join(map(str, survivors)) for r in rosters), str(rosters))
            back = Fake(port)
            peers.append(back)
            check(f"{limit} joueurs : la place liberee est reprise avec le plus petit identifiant libre",
                  back.pid == gone.pid and not back.closed(0.3), f"{back.pid} / {gone.pid}")
            if limit >= 3:
                # Une position de J1 parvient a chacun des autres, avec son identifiant.
                peers[0].send(MTX)
                got = [p.expect("MTX ") for p in peers[1:]]
                check(f"{limit} joueurs : la pose d'un joueur parvient a tous les autres",
                      all(g.startswith(f"MTX {peers[0].pid} ") for g in got), str(got))
            pilot.close()
        finally:
            for p in peers:
                p.close()
            relay.kill()
            relay.wait()
    # Par defaut (version 1.0 a deux) : deux places.
    port = free_port()
    relay = start_relay(port, None, relay_default=True)
    peers = []
    try:
        peers += [Fake(port), Fake(port)]
        time.sleep(0.1)
        third = Fake(port)
        peers.append(third)
        check("sans option, le relais garde deux places (FULL 2)", third.closed() and "FULL 2" in third.lines, str(third.lines))
    finally:
        for p in peers:
            p.close()
        relay.kill()
        relay.wait()
    # Mot de passe : la place n'est comptee qu'apres le defi.
    port = free_port()
    relay = start_relay(port, None, "--max-players", "2", "--password", "abc")
    peers = []
    try:
        a, b = Fake(port, password="abc"), Fake(port, password="abc")
        peers += [a, b]
        a.expect("WELCOME")
        b.expect("WELCOME")
        wrong = Fake(port, password="zzz")
        peers.append(wrong)
        check("mot de passe : un intrus refuse par DENY sans FULL", wrong.closed() and "DENY" in wrong.lines, str(wrong.lines))
        third = Fake(port, password="abc")
        peers.append(third)
        check("mot de passe : le troisieme joueur authentifie recoit FULL 2", third.closed() and "FULL 2" in third.lines,
              str(third.lines))
    finally:
        for p in peers:
            p.close()
        relay.kill()
        relay.wait()


def encounter_tests(check):
    """Rencontres communes : ouverture à deux présents, dégâts par tentative, fermeture au départ, rien pour un absent."""
    port = free_port()
    relay = start_relay(port, None)
    boss = "067c1183"
    try:
        g, h, x = Fake(port), Fake(port), Fake(port)
        for c in (g, h):
            c.send(MTX)
        x.send(f"{MTX_MATRIX} 0 Dungeon/Remains")  # même ennemi annoncé, mais dans une autre carte
        time.sleep(0.2)
        g.send(f"ENC {boss} 8000 8000")
        x.send(f"ENC {boss} 8000 8000")
        g.pump(0.4)
        check("rencontre : un seul joueur présent dans la carte, rien n'est ouvert", not g.take("ENCON"), str(g.lines))
        h.send(f"ENC {boss} 7500 8000")
        on_g, on_h = g.expect("ENCON"), h.expect("ENCON")
        attempt = on_g.split()[3]
        check("rencontre : deux présents -> même tentative, vie de départ commune (minimum)",
              on_g == on_h and on_g.split()[4] == "7500" and on_g.endswith("MainField"), f"{on_g} / {on_h}")
        x.pump(0.3)
        check("rencontre : le joueur d'une autre carte n'y entre pas", not x.take("ENCON"), str(x.lines))
        g.send(f"ENCD {boss} {attempt} 300")
        h.send(f"ENCD {boss} {attempt} 200")
        d_h, d_g = h.expect("ENCD"), g.expect("ENCD")
        check("rencontre : coups simultanés, chacun reçoit les dégâts de l'autre",
              d_h.split()[2:5] == [boss, attempt, "300"] and d_g.split()[2:5] == [boss, attempt, "200"], f"{d_h} / {d_g}")
        g.send(f"ENCD {boss} {int(attempt) - 1} 999")
        h.pump(0.3)
        check("rencontre : dégâts d'une autre tentative refusés", not h.take("ENCD"), str(h.lines))
        x.pump(0.2)
        check("rencontre : aucun dégât transmis au joueur absent", not x.take("ENCD"), str(x.lines))
        # h meurt ou part : il n'annonce plus sa présence ; g reste et continue d'annoncer.
        h.close()
        off = g.expect("ENCOFF", seconds=5.0)
        check("rencontre : départ du partenaire -> fermeture chez celui qui reste", off.split()[2:4] == [boss, attempt], off)
        h2 = Fake(port)
        h2.send(MTX)
        time.sleep(0.2)
        g.send(f"ENC {boss} 7000 8000")
        h2.send(f"ENC {boss} 8000 8000")
        again = g.expect("ENCON")
        check("rencontre : retour du partenaire -> nouvelle tentative, sans reprise de l'ancienne",
              int(again.split()[3]) > int(attempt) and again.split()[4] == "7000", again)
        again_h = h2.expect("ENCON")
        check("rencontre : le joueur reconnecté reçoit la même tentative", again == again_h, again_h)
        new_attempt = again.split()[3]
        g.send(f"ENCD {boss} {attempt} 350\nENCD {boss} {new_attempt} 125")
        first = h2.expect("ENCD")
        check("rencontre : seuls les dégâts de la nouvelle tentative atteignent le joueur reconnecté",
              first.split()[2:5] == [boss, new_attempt, "125"], first)
        for c in (g, h2, x):
            c.close()
    finally:
        relay.kill()
        relay.wait()


def encounter_four_tests(check):
    """Rencontre commune a trois puis quatre joueurs : degats transmis une fois a chaque autre membre, jamais a
    l'emetteur ni a un non-membre ; entree et depart d'un membre ouvrent une nouvelle tentative."""
    port = free_port()
    relay = start_relay(port, None, "--max-players", "4")
    foe = "5a5a0001"  # ennemi ordinaire (pas de phase de boss)
    players = []

    def latest_open(group):
        """Derniere tentative ouverte chez chacun (une entree ou un depart peut en ouvrir plusieurs de suite)."""
        time.sleep(0.4)
        seen = []
        for p in group:
            p.pump(0.3)
            opened = p.take(f"ENCON 0 {foe} ")
            p.take("ENCOFF")
            seen.append(opened[-1] if opened else "(aucune)")
        return seen
    try:
        a, b, c, d = players = [Fake(port) for _ in range(4)]
        for p in players:
            p.send(MTX)
        time.sleep(0.2)
        for p, life in ((a, 300), (b, 280), (c, 300)):
            p.send(f"ENC {foe} {life} 300")
        # Selon l'ordre d'arrivee, deux joueurs ouvrent d'abord, puis le troisieme rouvre une tentative a trois.
        time.sleep(0.4)
        opened = []
        for p in (a, b, c):
            p.pump(0.3)
            opened.append(p.take(f"ENCON 0 {foe} ")[-1])
            p.take("ENCOFF")
        attempt = opened[0].split()[3]
        check("rencontre a 3 : meme tentative chez les trois, vie de depart minimale",
              len(set(opened)) == 1 and opened[0].split()[4] == "280", " / ".join(opened))
        d.pump(0.3)
        check("rencontre a 3 : le quatrieme, dans la carte mais absent du combat, n'y entre pas", not d.take("ENCON"), str(d.lines))
        c.send(f"ENCD {foe} {attempt} 40")
        got_a, got_b = a.expect("ENCD"), b.expect("ENCD")
        check("rencontre a 3 : coup de J3 recu par J1 et J2",
              got_a.split()[1:5] == [str(c.pid), foe, attempt, "40"] and got_a == got_b, f"{got_a} / {got_b}")
        for p in (a, b, c):
            p.pump(0.3)
        check("rencontre a 3 : le coup n'est transmis qu'une fois et pas renvoye a l'emetteur",
              not a.take("ENCD") and not b.take("ENCD") and not c.take("ENCD"), f"{a.lines} {b.lines} {c.lines}")
        # Coups simultanes de J1 et J3 : J2 recoit les deux, une fois chacun ; J1 et J3 recoivent celui de l'autre.
        # Presence rafraichie comme le fait le module (ENC chaque seconde) ; si elle avait expire, on suit la tentative rouverte.
        for p, life in ((a, 300), (b, 280), (c, 300)):
            p.send(MTX)
            p.send(f"ENC {foe} {life} 300")
        reopened = latest_open((a, b, c))
        if reopened[0] != "(aucune)":
            attempt = reopened[0].split()[3]
        a.send(f"ENCD {foe} {attempt} 15")
        c.send(f"ENCD {foe} {attempt} 25")
        time.sleep(0.3)
        for p in (a, b, c, d):
            p.pump(0.3)
        on_b = sorted((l.split()[1], l.split()[4]) for l in b.take("ENCD"))
        on_a = [(l.split()[1], l.split()[4]) for l in a.take("ENCD")]
        on_c = [(l.split()[1], l.split()[4]) for l in c.take("ENCD")]
        check("rencontre a 3 : coups simultanes, chacun recoit une fois les coups des autres",
              on_b == sorted([(str(a.pid), "15"), (str(c.pid), "25")]) and on_a == [(str(c.pid), "25")]
              and on_c == [(str(a.pid), "15")], f"J2 {on_b} J1 {on_a} J3 {on_c}")
        check("rencontre a 3 : aucun degat pour le joueur hors du combat", not d.take("ENCD"), str(d.lines))
        # J4 entre : nouvelle tentative a quatre, l'ancienne ne vaut plus.
        for p in players:
            p.send(MTX)
        d.send(f"ENC {foe} 300 300")
        for p in (a, b, c):
            p.send(f"ENC {foe} 220 300")
        four = latest_open((d, a, b, c))
        attempt4 = four[0].split()[3]
        check("rencontre a 4 : l'entree de J4 ferme l'ancienne tentative et en ouvre une commune aux quatre",
              len(set(four)) == 1 and int(attempt4) > int(attempt), " / ".join(four))
        b.send(f"ENCD {foe} {attempt} 99\nENCD {foe} {attempt4} 10")
        firsts = [p.expect("ENCD") for p in (a, c, d)]
        check("rencontre a 4 : seul le coup de la tentative en cours atteint les trois autres",
              all(l.split()[1:5] == [str(b.pid), foe, attempt4, "10"] for l in firsts), " / ".join(firsts))
        # J3 quitte le combat : les trois restants repartent sur une nouvelle tentative, sans J3.
        for p in players:
            p.send(MTX)
        c.send(f"ENC {foe} 0 0")
        for p in (a, b, d):
            p.send(f"ENC {foe} 210 300")
        after = latest_open((a, b, d))
        attempt3 = after[0].split()[3]
        d.send(f"ENCD {foe} {attempt3} 5")
        a.expect("ENCD")
        b.expect("ENCD")
        c.pump(0.4)
        check("rencontre : depart de J3 -> tentative a trois sans lui, il ne recoit plus de degats",
              len(set(after)) == 1 and int(attempt3) > int(attempt4) and not c.take("ENCD"), f"{after} {c.lines}")
    finally:
        for p in players:
            p.close()
        relay.kill()
        relay.wait()


def drop_four_tests(check):
    """Objets au sol a quatre : la chute d'un partenaire secondaire atteint chaque joueur de sa carte une fois ;
    les annonces de ramassage simultanees de deux non-lanceurs parviennent a tous (chacun applique drop_rules.hpp)."""
    port = free_port()
    relay = start_relay(port, None, "--max-players", "4")
    players = []
    try:
        a, b, c, d = players = [Fake(port) for _ in range(4)]
        for p in (a, b, c):
            p.send(MTX)
        d.send(f"{MTX_MATRIX} 0 Dungeon/Remains")
        time.sleep(0.2)
        c.send("GDRP 5 Weapon_Sword_001 10 20 30 1800")
        got = [p.expect(f"GDRP {c.pid} ") for p in (a, b)]
        check("objet au sol a 4 : la chute de J3 atteint J1 et J2 avec sa carte",
              all(l == f"GDRP {c.pid} 5 Weapon_Sword_001 10 20 30 1800 0 0 MainField" for l in got), " / ".join(got))
        for p in (a, b, c, d):
            p.pump(0.3)
        check("objet au sol a 4 : une seule copie chez chacun, rien pour l'emetteur ni pour un joueur d'une autre carte",
              not a.take("GDRP") and not b.take("GDRP") and not c.take("GDRP") and not d.take("GDRP"), f"{d.lines}")
        # J1 et J2 ramassent ensemble l'objet de J3 : chaque annonce parvient a tous les autres.
        a.send(f"GPCK 5 {c.pid} 0")
        b.send(f"GPCK 5 {c.pid} 0")
        time.sleep(0.3)
        for p in (a, b, c, d):
            p.pump(0.3)
        seen = {p.pid: sorted(l.split()[1] for l in p.take("GPCK ")) for p in (a, b, c, d)}
        check("ramassage simultane a 4 : chacun recoit l'annonce des autres ramasseurs, une fois",
              seen[a.pid] == [str(b.pid)] and seen[b.pid] == [str(a.pid)]
              and seen[c.pid] == sorted([str(a.pid), str(b.pid)]) and seen[d.pid] == sorted([str(a.pid), str(b.pid)]), str(seen))
    finally:
        for p in players:
            p.close()
        relay.kill()
        relay.wait()


def life_prev_tests(check):
    """Protocole 8 : LIFE porte la vie avant le coup ; coups simultanes de deux joueurs transmis une fois a chacun."""
    port = free_port()
    relay = start_relay(port, None, "--max-players", "4")
    players = []
    try:
        a, b, c = players = [Fake(port) for _ in range(3)]
        for p in players:
            p.send(MTX)
        time.sleep(0.2)
        a.send("LIFE 52859ed1 8 13")
        b.send("LIFE 52859ed1 11 13")
        time.sleep(0.3)
        for p in players:
            p.pump(0.3)
        seen = {p.pid: sorted(p.take("LIFE ")) for p in players}
        check("vie a 3 : chaque coup simultane (avec la vie d'avant) atteint une fois les deux autres joueurs",
              seen[a.pid] == [f"LIFE {b.pid} 52859ed1 11 13 MainField"]
              and seen[b.pid] == [f"LIFE {a.pid} 52859ed1 8 13 MainField"]
              and seen[c.pid] == sorted([f"LIFE {a.pid} 52859ed1 8 13 MainField", f"LIFE {b.pid} 52859ed1 11 13 MainField"]),
              str(seen))
        a.send("LIFE 52859ed1 x 13")
        c.pump(0.3)
        check("vie : une valeur non entiere est refusee", not c.take("LIFE"), str(c.lines))
    finally:
        for p in players:
            p.close()
        relay.kill()
        relay.wait()


def saved_four_tests(check):
    """Sauvetage a 2, 3 et 4 : SAVED <metres> [<sauveteur>] atteint une fois chacun des autres joueurs."""
    port = free_port()
    relay = start_relay(port, None, "--max-players", "4")
    players = []
    try:
        a, b = Fake(port), Fake(port)
        players = [a, b]
        for p in players:
            p.send(MTX)
        time.sleep(0.2)
        b.send("SAVED 9")
        a.pump(0.4)
        check("sauvetage a 2 : l'ancien format (sans sauveteur) passe tel quel",
              a.take("SAVED ") == [f"SAVED {b.pid} 9"], str(a.lines))
        c, d = Fake(port), Fake(port)
        players += [c, d]
        for p in (c, d):
            p.send(MTX)
        time.sleep(0.2)
        d.send(f"SAVED 12 {c.pid}")
        b.send(f"SAVED 40 {a.pid}")
        time.sleep(0.3)
        for p in players:
            p.pump(0.3)
        seen = {p.pid: sorted(p.take("SAVED ")) for p in players}
        both = sorted([f"SAVED {d.pid} 12 {c.pid}", f"SAVED {b.pid} 40 {a.pid}"])
        check("sauvetage a 4 : deux joueurs releves en meme temps, chacun annonce une fois aux trois autres avec son sauveteur",
              seen[a.pid] == both and seen[c.pid] == both
              and seen[b.pid] == [f"SAVED {d.pid} 12 {c.pid}"] and seen[d.pid] == [f"SAVED {b.pid} 40 {a.pid}"],
              str(seen))
        d.send("SAVED 12 x")
        c.pump(0.3)
        check("sauvetage : un sauveteur non entier est refuse", not c.take("SAVED"), str(c.lines))
    finally:
        for p in players:
            p.close()
        relay.kill()
        relay.wait()


def encounter_progress_tests(check):
    """Un retour hors phase reste individuel et la nouvelle tentative ne rejoue rien."""
    port = free_port()
    relay = start_relay(port, None)
    a = b = None
    ganon, beast = "067c1183", "9b3e2eff"
    try:
        a, b = Fake(port), Fake(port)
        for c in (a, b):
            c.send(f"{MTX}\nSTATE")
            c.expect("STATEEND")
        a.send(f"ENC {ganon} 116 8000\nENC {beast} 6 8")
        b.send(f"ENC {ganon} 4000 8000\nENC {beast} 6 8")
        old_g = a.expect(f"ENCON 0 {ganon} ").split()[3]
        old_b = a.expect(f"ENCON 0 {beast} ").split()[3]
        b.expect(f"ENCON 0 {ganon} ")
        b.expect(f"ENCON 0 {beast} ")
        departed = b.pid
        b.close()
        check("reconnexion boss : départ clôt les deux tentatives",
              a.expect(f"ENCOFF 0 {ganon} ").split()[3] == old_g and a.expect(f"ENCOFF 0 {beast} ").split()[3] == old_b)

        a.expect(f"BYE {departed}")
        b = Fake(port)
        b.send(f"{MTX}\nSTATE")
        b.expect("STATEEND")
        a.send(f"ENC {ganon} 116 8000\nENC {beast} 6 8")
        b.send(f"ENC {ganon} 8000 8000\nENC {beast} 8 8\nHP 8 16")
        a.expect(f"HP {b.pid} ")
        a.send(f"ENCD {ganon} {old_g} 115\nENCD {beast} {old_b} 5\nHP 8 16")
        b.expect(f"HP {a.pid} ")
        check("reconnexion boss : 8000 contre 116 et 8 contre 6 restent individuels",
              not any(c.take("ENCON ") or c.take("ENCD ") for c in (a, b)))

        b.send(f"ENC {ganon} 4000 8000\nENC {beast} 6 8")
        new_g = a.expect(f"ENCON 0 {ganon} ").split()[3]
        new_b = a.expect(f"ENCON 0 {beast} ").split()[3]
        b.expect(f"ENCON 0 {ganon} ")
        b.expect(f"ENCON 0 {beast} ")
        check("reconnexion boss : la progression locale ouvre de nouvelles tentatives",
              int(new_g) > int(old_g) and int(new_b) > int(old_b))

        a.send(f"ENC {beast} 5 8\nENCD {beast} {old_b} 5\nENCD {beast} {new_b} 1")
        damage = b.expect("ENCD ")
        check("reconnexion boss : le décalage d'une annonce garde le nouveau coup et écarte l'ancien",
              damage.split()[2:5] == [beast, new_b, "1"] and not b.take("ENCOFF "))
    finally:
        if a is not None:
            a.close()
        if b is not None:
            b.close()
        relay.kill()
        relay.wait()


def beast_eye_tests(check):
    port = free_port()
    relay = start_relay(port, None)
    a = b = None
    h = "9b3e2eff"
    try:
        a, b = Fake(port), Fake(port)
        a.send(f"CAP BEAST 1\n{MTX}\nSTATE")
        check("yeux : le relais confirme l'extension facultative du protocole v7",
              a.expect("CAP BEAST ") == "CAP BEAST 1")
        a.expect("STATEEND")
        b.send(f"{MTX}\nSTATE")
        b.expect("STATEEND")
        a.send(f"ENB {h} 8 8 23fff MainField")
        b.send(f"ENC {h} 8 8 MainField\nHP 8 16")
        a.expect(f"HP {b.pid} ")
        check("yeux : un module historique ne rejoint pas la tentative indexee", not a.take("ENCON "))
        check("yeux : le mode incompatible est annonce au client compatible",
              a.expect("BEASTMIX") == "BEASTMIX" and not b.take("BEASTMIX"))

        b.send(f"ENB {h} 8 8 23fff MainField")
        attempt = a.expect("ENCON ").split()[3]
        b.expect("ENCON ")
        a.send(f"ENCD {h} {attempt} 5\nENEYE {h} {attempt} 17 MainField\nENEYE {h} {attempt} 0 MainField")
        hit = b.expect("ENEYE ")
        check("yeux : un index valide est transmis, les degats bruts et l'oeil final sont ignores",
              hit.split()[2:5] == [h, attempt, "0"] and not b.take("ENCD "))

        b.send(f"ENEYE {h} {attempt} 0 MainField\nENEYE {h} {attempt} 3 MainField\nHP 8 16")
        second = a.expect("ENEYE ")
        a.expect(f"HP {b.pid} ")
        check("yeux : deux coups sur le meme oeil comptent une fois et un autre oeil est conserve",
              second.split()[2:5] == [h, attempt, "3"] and not a.take("ENEYE "))

        departed = b.pid
        b.close()
        a.expect("ENCOFF ")
        a.expect(f"BYE {departed}")
        b = Fake(port)
        b.send(f"{MTX}\nSTATE")
        b.expect("STATEEND")
        a.send(f"ENB {h} 6 8 23ff6 MainField")
        b.send(f"ENB {h} 6 8 23ff5 MainField\nHP 8 16")
        a.expect(f"HP {b.pid} ")
        check("yeux : la meme vie avec des yeux differents laisse deux combats individuels", not a.take("ENCON "))
        b.send(f"ENB {h} 6 8 23ff6 MainField")
        new = a.expect("ENCON ").split()[3]
        b.expect("ENCON ")
        b.send(f"ENEYE {h} {attempt} 5 MainField\nENEYE {h} {new} 3 MainField\nENEYE {h} {new} 4 MainField")
        hit = a.expect("ENEYE ")
        check("yeux : nouvelle tentative, ni ancien impact ni oeil deja retire ne sont rejoues",
              int(new) > int(attempt) and hit.split()[2:5] == [h, new, "4"])
    finally:
        if a is not None:
            a.close()
        if b is not None:
            b.close()
        relay.kill()
        relay.wait()


def beast_eye_delay_tests(check):
    port = free_port()
    relay = start_relay(port, None, "--lag", "250")
    a = b = None
    h = "9b3e2eff"
    presence = f"ENB {h} 8 8 23fff MainField"
    try:
        a, b = Fake(port), Fake(port)
        for peer in (a, b):
            peer.send(f"CAP BEAST 1\n{MTX}\n{presence}")
        first = b.expect("ENCON ").split()[3]
        a.expect("ENCON ")

        # Le coup et le départ entrent dans le même lot TCP. Aucun changement de carte.
        a.send(f"ENEYE {h} {first} 0 MainField\nENC {h} 0 0 MainField\n{presence}")
        off = b.expect("ENCOFF ")
        second = b.expect("ENCON ").split()[3]
        check("yeux : un impact en file expire si sa tentative se ferme sur la meme carte",
              off.split()[3] == first and int(second) > int(first) and not b.take("ENEYE "))

        a.send(f"ENEYE {h} {second} 4 MainField")
        check("yeux : le premier impact de la nouvelle tentative reste livrable avec latence",
              b.expect("ENEYE ").split()[2:5] == [h, second, "4"])
    finally:
        if a is not None:
            a.close()
        if b is not None:
            b.close()
        relay.kill()
        relay.wait()


def dialogue_line_tests(check):
    port = free_port()
    relay = start_relay(port, None, "--lag", "140")
    players = []
    bank = "RitoUmayadoMini_HotRecipe"
    try:
        a, b, away = [Fake(port) for _ in range(3)]
        players.extend((a, b, away))
        a.send(f"{MTX}\nSTATE")
        b.send(f"{MTX}\nSTATE")
        away.send(f"{MTX_MATRIX} 0 CDungeon/Dungeon061\nSTATE")
        for player in players:
            player.expect("STATEEND")

        a.send(f"TLINE 17 1 {bank} Near00 MainField\nTLINE 17 1 {bank} talk03 MainField")
        check("réplique : premier identifiant livré au partenaire, sans bulle Near",
              b.expect("TLINE ") == f"TLINE {a.pid} 17 1 {bank} talk03 MainField")
        away.send("STATE")
        away.expect("STATEEND")
        check("réplique : aucune livraison dans une autre scène ni inclusion dans STATE", not away.take("TLINE "))

        a.send(f"TLINE 17 2 {bank} talk00 MainField\nTLINE 17 1 {bank} talk03 MainField\nTLINE 17 3 - - MainField")
        page = b.expect("TLINE ")
        end = b.expect("TLINE ")
        check("réplique : page suivante, réplique périmée écartée, fermeture explicite",
              page == f"TLINE {a.pid} 17 2 {bank} talk00 MainField" and end == f"TLINE {a.pid} 17 3 - - MainField")

        a.send(f"TLINE 18 1 {bank} talk03 MainField\n{MTX_MATRIX} 0 CDungeon/Dungeon061")
        b.send("STATE")
        b.expect("STATEEND")
        check("réplique : la sortie de carte annule une ligne en attente", not b.take("TLINE "))
    finally:
        for player in players:
            player.close()
        relay.kill()
        relay.wait()



def dialogue_read_tests(check):
    port = free_port()
    relay = start_relay(port, None, "--lag", "140")
    players = []
    scene = "MainField"
    bank = "RitoUmayadoMini_HotRecipe"
    try:
        a, b, legacy = [Fake(port) for _ in range(3)]
        players.extend((a, b, legacy))
        for player in players:
            player.send(f"{MTX}\nSTATE")
            player.expect("STATEEND")
        for player in (a, b):
            player.send("CAP TREAD 1")
            player.expect("CAP TREAD 1")

        line = f"TLINE {a.pid} 17 1 {bank} talk00 {scene}"
        a.send(f"TLINE 17 1 {bank} talk00 {scene}\nTREAD 17 1 300 {scene}")
        check("lecture : progression rattachee a la replique et a son initiateur",
              b.expect("TLINE ") == line and b.expect("TREAD ") == f"TREAD {a.pid} 17 1 300 {scene}")
        legacy.send("STATE")
        legacy.expect("STATEEND")
        check("lecture : le client historique conserve uniquement la replique",
              legacy.take("TLINE ") == [line] and not legacy.take("TREAD "))

        a.send(f"TREAD 17 1 100 {scene}\nTREAD 17 1 1001 {scene}\nTREAD 17 2 700 {scene}\nTREAD 17 1 999 {scene}")
        check("lecture : rejette les reculs, les valeurs hors limites et les autres pages",
              b.expect("TREAD ") == f"TREAD {a.pid} 17 1 999 {scene}")

        a.send(f"TLINE 17 2 - - {scene}\nTREAD 17 2 500 {scene}\nTREAD 17 1 1000 {scene}")
        check("lecture : la fermeture arrete la progression",
              b.expect("TLINE ") == f"TLINE {a.pid} 17 2 - - {scene}" and not b.take("TREAD "))

        a.send(f"TLINE 18 1 {bank} talk03 {scene}\nTREAD 18 1 100 {scene}\n{MTX_MATRIX} 0 CDungeon/Dungeon061")
        b.send("STATE")
        b.expect("STATEEND")
        check("lecture : sortie de carte, progression en file ecartee", not b.take("TREAD "))
    finally:
        for player in players:
            player.close()
        relay.kill()
        relay.wait()



def dialogue_resume_tests(check):
    port = free_port()
    relay = start_relay(port, None, "--lag", "140")
    players = []
    scene = "MainField"
    bank = "RitoUmayadoMini_HotRecipe"

    def join(player):
        player.send(f"{MTX}\nCAP TREAD 1\nSTATE")
        player.expect("CAP TREAD 1")
        player.expect("STATEEND")

    try:
        a, b = [Fake(port) for _ in range(2)]
        players.extend((a, b))
        join(a)
        join(b)
        page_a = f"TLINE 17 2 {bank} talk00 {scene}"
        read_a = f"TREAD 17 2 650 {scene}"
        a.send(f"{page_a}\n{read_a}")
        b.send(f"TLINE 17 2 {bank} talk05 {scene}\nTREAD 17 2 150 {scene}")
        check("lecture : deux conversations simultanees gardent leur propre initiateur",
              a.expect("TLINE ") == f"TLINE {b.pid} 17 2 {bank} talk05 {scene}"
              and b.expect("TLINE ") == f"TLINE {a.pid} 17 2 {bank} talk00 {scene}"
              and a.expect("TREAD ") == f"TREAD {b.pid} 17 2 150 {scene}"
              and b.expect("TREAD ") == f"TREAD {a.pid} 17 2 650 {scene}")

        next_heartbeat = time.monotonic() + .46
        b.close()
        a.expect(f"BYE {b.pid}")
        returning = Fake(port)
        players.append(returning)
        join(returning)
        check("lecture : STATE ne rejoue aucune replique apres la reconnexion",
              not returning.take("TLINE ") and not returning.take("TREAD "))
        time.sleep(max(0, next_heartbeat - time.monotonic()))
        a.send(f"{page_a}\n{read_a}")
        check("lecture : la replique active et son curseur reviennent au rafraichissement",
              returning.expect("TLINE ") == f"TLINE {a.pid} 17 2 {bank} talk00 {scene}"
              and returning.expect("TREAD ") == f"TREAD {a.pid} 17 2 650 {scene}")
    finally:
        for player in players:
            player.close()
        relay.kill()
        relay.wait()


def encounter_visit_tests(check):
    """Les dégâts en file et les tentatives suivent la visite de chaque participant."""
    port = free_port()
    relay = start_relay(port, None, "--lag", "220", "--jitter", "20")
    peers = []
    boss = "88983cc1"
    away = f"{MTX_MATRIX} 0 CDungeon/Dungeon061"
    try:
        j1, j2, j3 = [Fake(port) for _ in range(3)]
        peers.extend((j1, j2, j3))
        j1.send(f"{MTX}\nENC {boss} 2000 2000 MainField")
        j2.send(f"{MTX}\nENC {boss} 2000 2000 CDungeon/Dungeon061")
        j2.send("HP 15 16")
        j1.expect(f"HP {j2.pid} 15 16")
        check("rencontre : une présence portant une autre carte est ignorée", not j1.take("ENCON"))
        j2.send(f"ENC {boss} 2000 2000 MainField")
        first = j1.expect("ENCON").split()[3]
        j2.expect("ENCON")

        j1.send(f"ENCD {boss} {first} 30 MainField")
        time.sleep(0.06)  # la file est alimentée, sa première écriture est encore différée
        j2.send(f"{away}\n{MTX}\nENC {boss} 2000 2000 MainField")
        off = j1.expect("ENCOFF")
        second = j1.expect("ENCON").split()[3]
        j2.expect("ENCON")
        check("rencontre : aller-retour du destinataire, dégâts en file écartés",
              not j2.take("ENCD") and off.split()[3] == first and int(second) > int(first))

        j1.send(f"ENCD {boss} {second} 40 MainField\n{away}\n{MTX}\nENC {boss} 2000 2000 MainField")
        j2.expect("ENCOFF")
        third = j2.expect("ENCON").split()[3]
        j1.expect("ENCON")
        check("rencontre : aller-retour de la source, dégâts en file écartés",
              not j2.take("ENCD") and int(third) > int(second))

        j3.send(f"{MTX}\nENC {boss} 2000 2000 MainField")
        j1.expect("ENCOFF")
        fourth = j1.expect("ENCON").split()[3]
        j2.expect("ENCOFF")
        j2.expect("ENCON")
        check("rencontre : arrivée d'un troisième joueur, tentative commune neuve",
              j3.expect("ENCON").split()[3] == fourth and int(fourth) > int(third))

        j1.send(f"ENCD {boss} {third} 90 MainField\nENCD {boss} {fourth} 7 MainField")
        for other in (j2, j3):
            check(f"rencontre : J{other.pid} ne reçoit que le dégât de la tentative active",
                  other.expect("ENCD").split()[3:5] == [fourth, "7"])

        j1.send(f"ENC {boss} 0 0 MainField")
        stopped = j2.expect("ENCOFF")
        fifth = j2.expect("ENCON").split()[3]
        check("rencontre : retrait explicite, les joueurs restants changent de tentative",
              stopped.split()[3] == fourth and int(fifth) > int(fourth))
    finally:
        for peer in peers:
            peer.close()
        relay.kill()
        relay.wait()


def ledger_four_tests(tmp, check):
    """Échanges à 3 et 4 joueurs : destinataire choisi, dépôt proposé à lui seul, persistance au redémarrage."""
    profiles = ["a" * 32, "b" * 32, "c" * 32, "d" * 32]
    t13, t34, t21, bad, mine = "5" * 32, "6" * 32, "7" * 32, "8" * 32, "9" * 32
    path = os.path.join(tmp, "ledger4.sqlite3")
    port = free_port()
    relay = start_relay(port, None, "--ledger", path, "--max-players", "4")
    players = []
    try:
        players = [Fake(port) for _ in range(4)]
        j1, j2, j3, j4 = players
        for p, prof in zip(players, profiles):
            p.send(f"PROF {prof}")
            p.expect("CAP")
        time.sleep(0.3)
        for p in players:
            p.pump(0.1)
            p.take("TXPEER")
        # J1 -> J3 : seul J3 (et le donneur) voit le dépôt ; J2 et J4 ne peuvent pas le réclamer.
        j1.send(f"TXO {t13} Weapon_Sword_001 1 2200 0 0 {j3.pid}")
        check("échange à 4 : intention adressée à J3 acceptée", j1.expect(f"TXA {t13}") == f"TXA {t13} INTENT")
        j1.send(f"TXD {t13} 10")
        j1.expect(f"TXA {t13} ESCROW")
        offer = j3.expect(f"TXV {t13}")
        for p in players:
            p.pump(0.3)
        check("échange à 4 : le dépôt J1 -> J3 n'est proposé qu'à J3 et au donneur",
              offer.startswith(f"TXV {t13} {j1.pid} Weapon_Sword_001")
              and not [l for l in j2.take("TXV") + j4.take("TXV") if t13 in l], offer)
        j2.send(f"TXC {t13}")
        j4.send(f"TXC {t13}")
        check("échange à 4 : J2 et J4 ne peuvent pas réclamer un dépôt adressé à J3",
              j2.expect(f"TXF {t13}").endswith("pas_le_destinataire") and j4.expect(f"TXF {t13}").endswith("pas_le_destinataire"))
        j3.send(f"TXC {t13}")
        check("échange à 4 : J3 obtient l'objet", j3.expect(f"TXA {t13}") == f"TXA {t13} ASSIGNED")
        j3.send(f"TXK {t13} 5")
        check("échange à 4 : crédit sauvegardé chez J3", j3.expect(f"TXA {t13}") == f"TXA {t13} DELIVERED")
        # Croisés et simultanés : J3 -> J4 et J2 -> J1 en même temps.
        j3.send(f"TXO {t34} Item_Fruit_A 3 0 0 0 {j4.pid}\nTXD {t34} 6")
        j2.send(f"TXO {t21} Weapon_Bow_001 1 50 0 0 {j1.pid}\nTXD {t21} 8")
        o4 = j4.expect(f"TXV {t34}")
        o1 = j1.expect(f"TXV {t21}")
        for p in players:
            p.pump(0.3)
        leaked = [l for l in j1.take("TXV") + j2.take("TXV") if t34 in l] + [l for l in j3.take("TXV") + j4.take("TXV") if t21 in l]
        check("échange à 4 : deux dépôts croisés simultanés, chacun proposé à son seul destinataire",
              o4.startswith(f"TXV {t34} {j3.pid} Item_Fruit_A 3") and o1.startswith(f"TXV {t21} {j2.pid} Weapon_Bow_001")
              and not leaked, str(leaked))
        # Destinataire absent ou soi-même : refus, l'objet reste chez le donneur.
        j1.send(f"TXO {bad} Item_Fruit_A 1 0 0 0 99")
        check("échange à 4 : destinataire absent refusé", j1.expect(f"TXF {bad}") == f"TXF {bad} destinataire")
        j1.send(f"TXO {mine} Item_Fruit_A 1 0 0 0 {j1.pid}")
        check("échange à 4 : se choisir soi-même est refusé", j1.expect(f"TXF {mine}") == f"TXF {mine} destinataire")
        j1.send(f"TXO {bad} Item_Fruit_A 1 0 0 0 x")
        check("échange à 4 : destinataire non entier refusé", j1.expect(f"TXF {bad}") == f"TXF {bad} format")
    finally:
        for p in players:
            p.close()
        relay.kill()
        relay.wait()

    # Redémarrage du relais : J4 revient (nouvelle connexion, même profil) et retrouve son dépôt ; J2 ne le voit pas.
    relay = start_relay(port, None, "--ledger", path, "--max-players", "4")
    players = []
    try:
        j2b, j4b = Fake(port), Fake(port)
        players = [j2b, j4b]
        j2b.send(f"PROF {profiles[1]}")
        j2b.expect("CAP")
        j4b.send(f"PROF {profiles[3]}")
        j4b.expect("CAP")
        back = j4b.expect(f"TXV {t34}")
        j2b.pump(0.4)
        check("échange à 4 : après redémarrage, le dépôt adressé revient à son seul destinataire",
              back.startswith(f"TXV {t34} ") and not [l for l in j2b.take("TXV") if t34 in l], back)
        j2b.send(f"TXC {t34}")
        check("échange à 4 : le destinataire reste enregistré après redémarrage",
              j2b.expect(f"TXF {t34}").endswith("pas_le_destinataire"))
        j4b.send(f"TXC {t34}")
        check("échange à 4 : J4 réclame son dépôt après redémarrage", j4b.expect(f"TXA {t34}") == f"TXA {t34} ASSIGNED")
    finally:
        for p in players:
            p.close()
        relay.kill()
        relay.wait()


def ledger_tests(tmp, check):
    """Journal des transferts (--ledger) : négociation, dépôt, attribution unique, redémarrage, réconciliation."""
    pa, pb, pc = "a" * 32, "b" * 32, "c" * 32
    tid, tid2, resumed = "1" * 32, "2" * 32, "4" * 32
    path = os.path.join(tmp, "ledger.sqlite3")
    port = free_port()
    relay = start_relay(port, None, "--ledger", path)
    try:
        g, h = Fake(port), Fake(port)
        g.send(f"PROF {pa}")
        cap = g.expect("CAP")
        session = cap.split()[3]
        check("journal : PROF -> CAP TXN 1 <partie>", cap.split()[:3] == ["CAP", "TXN", "1"] and len(session) == 32, cap)
        h.send(f"PROF {pb}")
        h.expect("CAP")
        peer_g = g.expect("TXPEER")
        peer_h = h.expect("TXPEER")
        check("journal : chacun apprend la capacité de l'autre",
              peer_g == f"TXPEER {h.pid} 1" and peer_h == f"TXPEER {g.pid} 1", f"{peer_g} / {peer_h}")
        g.send(f"TXO {tid} Weapon_Sword_001 1 2200 0 0")
        check("journal : intention acceptée", g.expect("TXA") == f"TXA {tid} INTENT")
        h.send(f"TXC {tid}")
        check("journal : rien n'est réclamable avant le débit sauvegardé", h.expect("TXF") == f"TXF {tid} pas_en_depot")
        h.pump(0.3)
        check("journal : l'intention seule n'est pas annoncée au partenaire", not h.take("TXV"), str(h.lines))
        g.send(f"TXD {tid} 10")
        check("journal : débit -> dépôt", g.expect("TXA") == f"TXA {tid} ESCROW")
        offer = h.expect("TXV")
        check("journal : le partenaire voit l'objet en dépôt",
              offer == f"TXV {tid} {g.pid} Weapon_Sword_001 1 2200 0 0 {pa}", offer)
        # Les deux réclament presque en même temps : une seule attribution.
        h.send(f"TXC {tid}")
        g.send(f"TXC {tid}")
        g.pump(0.4)
        h.pump(0.1)
        replies = g.take("TXA") + g.take("TXF") + h.take("TXA") + h.take("TXF")
        accepted = [r for r in replies if r.startswith("TXA")]
        check("journal : deux réclamations simultanées, une seule acceptée",
              len(accepted) == 1 and any(r.endswith("deja_attribue") for r in replies), str(replies))
        h_won = any(r == f"TXA {tid} ASSIGNED" for r in accepted) and f"TXT {tid} {h.pid}" in g.lines
        winner, loser = (h, g) if h_won else (g, h)
        g.take("TXT")
        h.take("TXT")
        loser.send(f"TXK {tid} 3")
        check("journal : le perdant ne peut pas confirmer de crédit", loser.expect("TXF").endswith("pas_le_receveur"))
        h.send(f"TXO {tid2} Weapon_Bow_001 1 50 0 0")
        h.expect("TXA")
        h.send(f"TXD {tid2} 4")
        h.expect("TXA")
        g.expect("TXV")
        # Chemin du jeu : débit confirmé par la réconciliation d'un point engagé (TXL/TXM/TXE), pas par TXD.
        tid3 = "3" * 32
        y = Fake(port)
        y.send(f"PROF {'d' * 32}")
        y.expect("CAP")
        y.send(f"TXO {tid3} Item_Fruit_A 1 0 0 0")
        y.expect("TXA")
        y.send("TXL 11")
        y.send(f"TXM D {tid3}")
        y.send("TXE")
        check("journal : point engagé avec le débit -> dépôt annoncé au partenaire",
              y.expect("TXR") == f"TXR {tid3} debit_confirme" and tid3 in [l.split()[1] for l in h.take("TXV") + [h.expect("TXV")]])
        y.send(f"TXC {tid3}")  # repris par son donneur : il sort du dépôt pour la suite de l'essai
        y.expect(f"TXA {tid3}")
        y.close()
        refused = "e" * 32
        g.send(f"TXO {refused} Item_Fruit_A 1 0 0 0\nTXD {refused} 12")
        g.expect(f"TXA {refused} INTENT")
        g.expect(f"TXA {refused} ESCROW")
        expected = f"TXV {refused} {g.pid} Item_Fruit_A 1 0 0 0 {pa}"
        check("journal : le donneur et le receveur voient le dépôt",
              g.expect(f"TXV {refused} ") == expected and h.expect(f"TXV {refused} ") == expected)
        h.send(f"TXN {refused}")
        check("journal : le refus est signalé au donneur", g.expect(f"TXN {refused}") == f"TXN {refused} {h.pid}")
        g.send(f"TXC {refused}")
        check("journal : le donneur peut reprendre le dépôt refusé", g.expect(f"TXA {refused} ").endswith("ASSIGNED"))
        h.send(f"TXC {refused}")
        check("journal : une reprise ne crée pas de deuxième attribution", h.expect(f"TXF {refused}").endswith("deja_attribue"))
        g.send(f"TXK {refused} 13")
        check("journal : une reprise attend le crédit sauvegardé", g.expect(f"TXA {refused}").endswith("DELIVERED"))
        g.close()
        h.close()
    finally:
        relay.kill()
        relay.wait()

    # Arrêt brutal puis redémarrage : la partie, l'attribution et le dépôt restent.
    relay = start_relay(port, None, "--ledger", path)
    try:
        w = Fake(port)
        w.send(f"PROF {pb if h_won else pa}")
        cap = w.expect("CAP")
        check("journal : identité de la partie conservée après un arrêt brutal", cap.split()[3] == session, cap)
        # Rattrapage à PROF : dépôt réclamable, attribution en cours à ce profil, transferts ouverts.
        w.pump(0.4)
        catch_offers = sorted(l.split()[1] for l in w.take("TXV"))
        catch_pending = w.take("TXP")
        role = "R" if h_won else "G"
        check("journal : PROF renvoie dépôts et attribution en cours (reprise sans rapport périmé)",
              catch_offers == sorted([tid, tid2]) and f"TXP {tid} ASSIGNED {role}" in catch_pending, f"{catch_offers} {catch_pending}")
        # Le gagnant s'est déconnecté sans sauvegarder le crédit : son point n'a pas le marqueur.
        w.send("TXL 2")
        if not h_won:
            w.send(f"TXM D {tid}")  # reprise par le donneur : le point contient son débit
        w.send(f"TXM D {tid2}")  # débit de tid2 présent si w en est le donneur, sinon marqueur sans effet
        w.send("TXE")
        rec = w.expect("TXR")
        end = w.expect("TXRE")
        check("journal : crédit non sauvegardé -> objet remis en dépôt", rec == f"TXR {tid} remis_en_depot" and end == "TXRE 1",
              f"{rec} {end}")
        w.pump(0.3)
        offers = sorted(l.split()[1] for l in w.take("TXV"))
        check("journal : la réconciliation liste les objets en dépôt", offers == sorted([tid, tid2]), str(offers))
        # Un nouveau profil reçoit un identifiant réseau libéré : il n'hérite d'aucun droit.
        x = Fake(port)
        x.send(f"PROF {pc}")
        x.expect("CAP")
        x.send(f"TXK {tid} 1")
        check("journal : identifiant réseau réutilisé, aucun droit sur le transfert", x.expect("TXF").endswith("pas_le_receveur"))
        x.send(f"TXC {tid}")
        check("journal : un objet remis en dépôt est de nouveau réclamable", x.expect("TXA") == f"TXA {tid} ASSIGNED")
        x.send(f"TXK {tid} 1")
        x.send(f"TXK {tid} 1")
        check("journal : confirmation de crédit idempotente",
              x.expect("TXA") == f"TXA {tid} DELIVERED" and x.expect("TXA") == f"TXA {tid} DELIVERED")
        # Solde : marqueur de crédit présent dans tous les points de x -> TXZ, puis renvoyé si un point le reporte.
        x.send(f"TXS C {tid}")
        check("journal : marqueur soldé (TXS -> TXZ)", x.expect("TXZ") == f"TXZ {tid} C")
        x.send("TXL 30")
        x.send(f"TXM C {tid}")
        x.send("TXE")
        x.expect("TXRE")
        check("journal : marqueur soldé revenu avec un point -> TXZ renvoyé", x.expect("TXZ") == f"TXZ {tid} C")
        x.send("TXO zz Weapon 1 1 0 0")
        check("journal : ligne mal formée refusée sans effet", x.expect("TXF").startswith("TXF zz"))
        x.send("TXU 4")
        x.expect("TXRE")
        resume_offer = f"TXO {resumed} Item_Mushroom_J 1 0 0 0"
        x.send(resume_offer)
        check("journal : point de provenance inconnue, dons suspendus",
              x.expect("TXF") == f"TXF {resumed} point_indetermine")
        x.send("TXL 31")
        x.send(f"TXM C {tid}")
        x.send(resume_offer)
        check("journal : rapport incomplet, dons toujours suspendus",
              x.expect("TXF") == f"TXF {resumed} point_indetermine")
        x.send("TXE")
        x.expect("TXRE")
        x.send(resume_offer)
        check("journal : point identifié après TXU, don de nouveau accepté",
              x.expect("TXA") == f"TXA {resumed} INTENT")
        sans = Fake(port)
        sans.send(f"TXC {tid2}")
        check("journal : sans profil, aucune opération", sans.expect("TXF") == f"TXF {tid2} sans_profil")
        donor = Fake(port) if h_won else w
        if h_won:
            donor.send(f"PROF {pa}")
            donor.expect("CAP")
        donor.send("TXL 1\nTXE")  # avant le débit d'un objet livré à x
        divergence = f"TXR {tid} divergence"
        check("journal : rechargement antérieur signalé au donneur et au receveur",
              donor.expect(divergence) == divergence and x.expect(divergence) == divergence)
        x.send(f"TXL 2\nTXM C {tid}\nTXE")
        check("journal : le point chargé retrouve la divergence ouverte", x.expect(divergence) == divergence)
        for c in {w, x, sans, donor}:
            c.close()
    finally:
        relay.kill()
        relay.wait()

    # Sans --ledger, PROF est ignoré : le plugin reste sur l'ancien chemin.
    port2 = free_port()
    relay = start_relay(port2, None)
    try:
        g = Fake(port2)
        g.send(f"PROF {pa}")
        g.pump(0.5)
        check("sans journal : aucune capacité annoncée", not g.take("CAP"), str(g.lines))
        g.close()
    finally:
        relay.kill()
        relay.wait()


def main():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond)))
        print(f"{'OK    ' if cond else 'ECHEC '} {name}{' : ' + detail if detail and not cond else ''}", flush=True)

    tmp = tempfile.mkdtemp(prefix="relaytest_")
    state = os.path.join(tmp, "state.json")
    port = free_port()
    relay = start_relay(port, state)  # 4 places : J3 plus bas
    try:
        time.sleep(0.3)  # la connexion de sonde de start_relay doit etre fermee cote relais
        a = Fake(port)
        b = Fake(port)
        check("identifiants 1 puis 2", (a.pid, b.pid) == (1, 2), f"{a.pid}, {b.pid}")

        # Version du protocole.
        relay_v, plugin_v = read_versions()
        check("meme version du protocole dans relay.py et protocol.hpp", relay_v == plugin_v, f"{relay_v} / {plugin_v}")
        hp = a.hello.split()
        check("HELLO donne la version du relais et un defi de 16 caracteres hexadecimaux",
              hp[:3] == ["HELLO", "1", str(VERSION)] and len(hp) == 4 and len(hp[3]) == 16 and all(ch in "0123456789abcdef" for ch in hp[3]),
              a.hello)
        check("... un defi neuf a chaque connexion", a.challenge != b.challenge, f"{a.challenge} / {b.challenge}")
        a.send("AUTH 0000")
        check("sans mot de passe, toute reponse au defi est acceptee (WELCOME)", a.expect("WELCOME") == "WELCOME")
        bad = Fake(port, version=VERSION - 1)
        refused = bad.closed()
        check("jeu de la version precedente refuse et deconnecte", refused and f"REFUSE {VERSION}" in bad.lines, str(bad.lines))
        bad.close()
        old = Fake(port, version=None)
        a.send(MTX)
        b.expect("MTX")
        old.pump(0.4)
        check("jeu sans version : il ne recoit rien de la session", not old.take("MTX"), str(old.lines))
        old.send(MTX)
        refused = old.closed()
        check("... et il est refuse des qu'il envoie un etat", refused and f"REFUSE {VERSION}" in old.lines, str(old.lines))
        old.close()
        a.pump(0.4)
        b.pump(0.1)
        check("... sans que son etat passe ni que son depart soit annonce", not a.take("MTX") and not a.take("BYE") and not b.take("BYE"),
              f"{a.lines} {b.lines}")

        a.send(MTX)
        line = b.expect("MTX")
        check("position de J1 retransmise avec son identifiant et la scene MainField", line == "MTX 1 " + MTX[4:], line)
        a.pump(0.3)
        check("J1 ne recoit pas sa propre position", not a.take("MTX"))
        b.send("POS 10 20 30")
        a.expect("POS 2 ")
        b.send("MTX 1 0 0 100001 0 1 0 20 0 0 1 30 0 MainField")
        b.send("EDST cafe0000 5.0")
        b.send("HP 9 16")
        a.expect("HP 2 ")
        a.take("MTX 2 ")
        check("un rapport d'ennemi exige une pose dans les bornes avec une carte",
              not (a.take("EOWN ") + a.take("EDST ")), str(a.lines))
        b.send(MTX)
        a.expect("MTX 2 ")
        scene = "CDungeon/Dungeon_A-036"
        a.send(f"{MTX_MATRIX} 6 {scene}")
        line = b.expect("MTX")
        check("animation et cle de scene conservees entre deux scenes", line == f"MTX 1 {MTX_MATRIX[4:]} 6 {scene}", line)
        long_scene = "CDungeon/" + "x" * 54
        a.send(f"{MTX_MATRIX} 0 {long_scene}")
        line = b.expect("MTX")
        check("cle de scene de 63 caracteres acceptee", line == f"MTX 1 {MTX_MATRIX[4:]} 0 {long_scene}", line)

        for invalid in ("", " 6", " MainField", " 1.5 MainField", " 1_0 MainField", " 6 mainfield",
                        " 6 Dungeon036", " 6 /Dungeon036", " 6 CDungeon/", " 6 CDungeon//Dungeon036",
                        " 6 CDungeon/Dungeon/036", " 6 CDungeon/Dungeon.036", " 6 CDungeon/Dungeon 036",
                        " 6 CDungeon/Dungeon\\036", f" 6 {long_scene}x", " 6 MainField extra"):
            a.send(MTX_MATRIX + invalid)
        a.sock.sendall(f"{MTX_MATRIX} 6 CDungeon/Dungéon036\n".encode("utf-8"))
        a.send("POS 1 2 3")  # termine les envois precedents et verifie le format historique
        pos = b.expect("POS ")
        check("MTX sans animation ou avec scene invalide, non ASCII ou trop longue ignore", not b.take("MTX "), str(b.lines))
        check("POS historique retransmis sans cle de scene", pos == "POS 1 1 2 3", pos)
        a.send("HP 4 12")
        check("coeurs d'un joueur retransmis avec son identifiant", b.expect("HP") == "HP 1 4 12")
        a.send("GEAR 1a2b3c4d 00000000 deadbeef")
        line = b.expect("GEAR")
        check("armure d'un joueur retransmise avec son identifiant", line == "GEAR 1 1a2b3c4d 00000000 deadbeef", line)
        wpn = "WPN 2 0badf00d " + " ".join(["0.100"] * 12)
        a.send(wpn)
        line = b.expect("WPN")
        check("objet porte retransmis avec l'identifiant", line == "WPN 1 " + wpn[4:], line)
        for slot in (9, -1, 6):
            a.send(f"WPN {slot} 0badf00d " + " ".join(["0.100"] * 12))
        a.send("ACT 99")
        b.expect("ACT")
        check("WPN emplacement 9 (ou hors de 0..5) non retransmis", not b.take("WPN"), str(b.lines))
        a.send("WPN 5 0badf00d " + " ".join(["0.100"] * 12))
        check("WPN emplacement 5 toujours accepte", b.expect("WPN").startswith("WPN 1 5 "))
        # Revenir a des poses fraiches sur la meme carte apres les tests de MTX.
        a.send(MTX)
        b.expect("MTX 1 ")
        b.send(MTX)
        a.expect("MTX 2 ")
        matrix = " ".join(["0.500"] * 12)
        bomb = f"BOMB 0 1 7 {matrix} 0 MainField"
        a.send(bomb)
        line = b.expect("BOMB")
        check("bombe de la tablette retransmise avec l'identifiant et la scene", line == "BOMB 1 " + bomb[5:], line)
        for bad in (f"BOMB 0 x 7 {matrix} 0 MainField", "BOMB 1 3 7 nan " + " ".join(["0.500"] * 11) + " 0 MainField",
                    "BOMB 1 3 7 " + " ".join(["0.500"] * 11) + " 0 MainField",
                    f"BOMB 0 0 7 {matrix} x MainField", f"BOMB 0 0 7 {matrix} 1 2 MainField",
                    f"BOMB 0 0 7 {matrix} 2 MainField", f"BOMB 0 0 7 {matrix} 1",
                    f"BOMB 0 0 7 {matrix} 1 CDungeon//Dungeon036"):
            a.send(bad)
        for slot in (2, -1, 99):
            a.send(f"BOMB {slot} 1 7 {matrix} 0 MainField")
        a.send("SAVED 12")
        line = b.expect("SAVED")
        check("sauvetage annonce au partenaire avec l'identifiant", line == "SAVED 1 12", line)
        check("BOMB incorrecte ou sans cle de scene valide non retransmise", not b.take("BOMB"), str(b.lines))
        exploded = f"BOMB 0 0 7 {matrix} 1 MainField"
        a.send(exploded)
        got = b.expect("BOMB")
        check("bombe explosee retransmise avec sa scene", got == "BOMB 1 " + exploded[5:], got)
        # Departs de feu (NOTES 6.24) : type 0..3, position finie et carte.
        a.send("FIRE 0 -630.25 128.50 -334.00 MainField")
        got = b.expect("FIRE")
        check("depart de feu retransmis avec l'identifiant et la scene", got == "FIRE 1 0 -630.25 128.50 -334.00 MainField", got)
        for bad in ("FIRE 4 1 2 3 MainField", "FIRE -1 1 2 3 MainField", "FIRE 0 nan 2 3 MainField",
                    "FIRE 0 1 2 MainField", "FIRE 0 1 2 3 4 MainField", "FIRE x 1 2 3 MainField", "FIRE 0 1 2 3"):
            a.send(bad)
        a.send("SAVED 13")
        b.expect("SAVED")
        check("FIRE hors des types 0..3, non fini, trop court ou trop long non retransmis", not b.take("FIRE"), str(b.lines))
        # Piliers de glace (NOTES 6.25) : emplacement 0..2, present 0/1, matrice finie et carte.
        ice = "ICE 2 5 1 " + " ".join(["0.250"] * 12) + " MainField"
        a.send(ice)
        got = b.expect("ICE")
        check("pilier de glace retransmis avec l'identifiant et la scene", got == "ICE 1 " + ice[4:], got)
        for bad in ("ICE 3 5 1 " + matrix, "ICE 0 5 2 " + matrix,
                    "ICE 0 5 1 nan " + " ".join(["0.250"] * 11), "ICE 0 5 1 " + " ".join(["0.250"] * 11)):
            a.send(bad + " MainField")
        a.send("SAVED 14")
        b.expect("SAVED")
        check("ICE hors des emplacements 0..2, present different de 0/1, non fini ou trop court non retransmis",
              not b.take("ICE"), str(b.lines))

        wheel = "HROT 3993a07b -0.5 -0.2 MainField"
        a.send(wheel)
        check("phase hydraulique transmise dans la carte commune", b.expect("HROT 1 ") == "HROT 1 " + wheel[5:])
        for bad in ("HROT 0 0 0 MainField", "HROT 100000000 0 0 MainField", "HROT 7 nan 0 MainField",
                    "HROT 7 3.2 0 MainField", "HROT 7 0 8.1 MainField", "HROT 7 0 0"):
            a.send(bad)
        a.send("SAVED 14")
        b.expect("SAVED")
        check("phase hydraulique invalide rejetee", not b.take("HROT "), str(b.lines))

        shatter = f"ICEX {b.pid} 2 5 MainField"
        a.send(shatter)
        check("destruction de glace transmise a son proprietaire", b.expect("ICEX 1 ") == "ICEX 1 " + shatter[5:])
        for bad in (f"ICEX {a.pid} 0 5 MainField", f"ICEX {b.pid} 3 5 MainField",
                    f"ICEX {b.pid} 0 0 MainField", f"ICEX {b.pid} 0 4294967296 MainField"):
            a.send(bad)
        a.send("SAVED 14")
        b.expect("SAVED")
        check("destruction de glace invalide rejetee", not b.take("ICEX "), str(b.lines))

        shrine_a, shrine_b = "CDungeon/Dungeon036", "CDungeon/Dungeon061"
        a.send(f"{MTX_MATRIX} 0 {shrine_a}")
        b.expect("MTX 1 ")
        b.send(f"{MTX_MATRIX} 0 {shrine_b}")
        a.expect("MTX 2 ")
        effects = (exploded, ice, "FIRE 0 10 20 30 MainField", wheel, shatter)
        effect_verbs = tuple(line.split()[0] + " " for line in effects)
        for effect in effects:
            a.send(effect.replace("MainField", shrine_a))
        a.send("HP 9 16")
        check("le canal global reste utilisable entre deux sanctuaires", b.expect("HP 1 ") == "HP 1 9 16")
        check("effets et phase hydraulique confines au sanctuaire",
              not any(b.take(kind) for kind in effect_verbs), str(b.lines))

        # Le meme placement peut exister dans deux cartes, aux memes coordonnees.
        shared_hash = "cafe0036"
        animation = f"EAS {shared_hash} QuickTurn 1"
        a.send(f"EMTX {shared_hash} 20.0 {MTX_MATRIX[4:]}")
        a.send(f"EDST {shared_hash} 20.0")
        a.send(animation)
        own_a = a.expect(f"EOWN {a.pid} {shared_hash} ")
        a.send("HP 9 16")
        b.expect("HP 1 ")
        foreign = b.take("EOWN ") + b.take("EDST ") + b.take("EMTX ")
        check("un sanctuaire ne recoit ni le bail, ni la position, ni la distance de l'autre",
              not foreign, str(foreign))
        foreign_animation = b.take("EAS ")
        check("un sanctuaire ne recoit pas l'animation du meme placement dans l'autre",
              not foreign_animation, str(foreign_animation))
        b.send(f"EDST {shared_hash} 5.0")
        b.send("HP 9 16")
        a.expect("HP 2 ")
        b.pump(0.1)
        own_b = b.take(f"EOWN {b.pid} {shared_hash} ")
        check("deux sanctuaires arbitrent independamment le meme placement",
              bool(own_b) and own_b[0].endswith(f" {shrine_b}") and own_a.endswith(f" {shrine_a}")
              and not a.take(f"EOWN {b.pid} {shared_hash} "), str(own_b))

        b.send(f"{MTX_MATRIX} 0 {shrine_a}")
        a.expect("MTX 2 ")
        b.take("EOWN ")
        a.take("EOWN ")
        a.send(f"EDST {shared_hash} 20.0")
        line = b.expect(f"EDST {a.pid} {shared_hash} ")
        check("les distances reprennent lorsque les joueurs partagent leur sanctuaire",
              line == f"EDST {a.pid} {shared_hash} 20.0 {shrine_a}", line)
        a.send(f"EMTX {shared_hash} 20.0 {MTX_MATRIX[4:]}")
        line = b.expect(f"EMTX {a.pid} {shared_hash} ")
        check("la matrice porte la carte du sanctuaire commun",
              line == f"EMTX {a.pid} {shared_hash} 20.0 {MTX_MATRIX[4:]} {shrine_a}", line)
        a.send(animation)
        line = b.expect("EAS ")
        check("l'animation retrouve son creneau dans la carte commune",
              line == f"EAS {a.pid} {shared_hash} QuickTurn 1 {shrine_a}", line)
        b.pump(1.05)
        check("le bail de l'autre sanctuaire ne suit pas le joueur",
              bool(b.take(f"EOWN {a.pid} {shared_hash} ")) and not b.take(f"EOWN {b.pid} {shared_hash} "), str(b.lines))
        a.send(f"{MTX_MATRIX} 0 {shrine_b}")
        a.send(f"{MTX_MATRIX} 0 {shrine_a}")
        b.pump(1.05)
        check("un aller-retour invalide la distance et le bail de la visite precedente",
              not b.take(f"EOWN {a.pid} {shared_hash} "), str(b.lines))
        b.take("MTX 1 ")

        b.send(f"{MTX_MATRIX} 0 {shrine_b}")
        a.expect("MTX 2 ")
        a.send(f"{MTX_MATRIX} 0 {shrine_a}")
        b.expect("MTX 1 ")
        drop = "GDRP 7 Weapon_Sword_001 10 20 30 1800"
        a.send(drop)
        a.send("KAGO 1")
        a.send("HP 9 16")
        b.expect("HP 1 ")
        foreign = b.take("GDRP ") + b.take("KAGO ")
        check("objets laches et effets des Prodiges confines a leur sanctuaire", not foreign, str(foreign))
        b.send("GPCK 6 1 0")
        check("le retrait d'une copie deja partagee peut traverser les cartes", a.expect("GPCK 2 ") == "GPCK 2 6 1 0")

        b.send(f"{MTX_MATRIX} 0 {shrine_a}")
        a.expect("MTX 2 ")
        a.send(drop)
        check("objet lache transmis avec le sanctuaire de la source", b.expect("GDRP 1 ") == "GDRP 1 " + drop[5:] + f" 0 0 {shrine_a}")
        a.send("KAGO 1")
        check("effet du Prodige dans la carte commune transmis", b.expect("KAGO 1 ") == "KAGO 1 1")
        for effect in effects:
            a.send(effect)  # ancienne carte de la source, recue apres la pose du nouveau sanctuaire
        a.send("HP 10 16")
        b.expect("HP 1 ")
        check("les effets mis en file sur la carte precedente restent ignores apres deplacement",
              not any(b.take(kind) for kind in effect_verbs), str(b.lines))
        restored = []
        for effect in effects:
            packet = effect.replace("MainField", shrine_a)
            a.send(packet)
            verb, payload = packet.split(" ", 1)
            restored.append(b.expect(verb + " ") == f"{verb} {a.pid} {payload}")
        check("effets et phase hydraulique repartent dans le meme sanctuaire", all(restored))
        a.send(MTX)
        b.expect("MTX 1 ")
        b.send(MTX)
        a.expect("MTX 2 ")

        # Interrupteurs au sol (NOTES 6.27) : HashId hexadecimal, 0 ou 1.
        a.send("SWST 1a2b3c4d 1")
        got = b.expect("SWST")
        check("interrupteur retransmis avec l'identifiant", got == "SWST 1 1a2b3c4d 1", got)
        for bad in ("SWST 1a2b3c4d 2", "SWST zz 1", "SWST 1a2b3c4d", "SWST 1a2b3c4d 1 0", "SWST 123456789 1"):
            a.send(bad)
        a.send("SAVED 15")
        b.expect("SAVED")
        check("SWST hors de 0/1, hachage invalide, trop court ou trop long non retransmis", not b.take("SWST"), str(b.lines))
        # Objets detruits (NOTES 6.28) : un HashId hexadecimal.
        a.send("ODEL 5e6f7a8b")
        got = b.expect("ODEL")
        check("objet detruit retransmis avec l'identifiant", got == "ODEL 1 5e6f7a8b", got)
        for bad in ("ODEL zz", "ODEL", "ODEL 1 2", "ODEL 123456789"):
            a.send(bad)
        a.send("SAVED 16")
        b.expect("SAVED")
        check("ODEL invalide, vide, trop long non retransmis", not b.take("ODEL"), str(b.lines))
        # Torches d'enigme (NOTES 6.29) : un HashId hexadecimal.
        a.send("TRCH 0a1b2c3d")
        got = b.expect("TRCH")
        check("torche allumee retransmise avec l'identifiant", got == "TRCH 1 0a1b2c3d", got)
        for bad in ("TRCH zz", "TRCH", "TRCH 1 2", "TRCH 123456789"):
            a.send(bad)
        a.send("SAVED 17")
        b.expect("SAVED")
        check("TRCH invalide, vide, trop long non retransmis", not b.take("TRCH"), str(b.lines))
        b.send("TROF 0a1b2c3d")
        got = a.expect("TROF")
        check("torche eteinte retransmise dans l'autre sens", got == "TROF 2 0a1b2c3d", got)
        for bad in ("TROF zz", "TROF", "TROF 1 2", "TROF 123456789", "TROF 0", "TROF -1"):
            b.send(bad)
        b.send("SAVED 17")
        a.expect("SAVED")
        check("TROF invalide non retransmis", not a.take("TROF"), str(a.lines))
        # Plateaux gyroscopiques (NOTES 6.31) : HashId et 9 nombres.
        a.send("GYRO 0a1b2c3d 1 0 0 0 0.97815 -0.20791 0 0.20791 0.97815")
        got = b.expect("GYRO")
        check("plateau gyroscopique retransmis avec l'identifiant", got == "GYRO 1 0a1b2c3d 1 0 0 0 0.97815 -0.20791 0 0.20791 0.97815", got)
        for bad in ("GYRO 0a1b2c3d 1 0 0 0 1 0 0 0", "GYRO zz 1 0 0 0 1 0 0 0 1", "GYRO 0a1b2c3d 1 0 0 0 1 0 0 0 nan"):
            a.send(bad)
        a.send("SAVED 18")
        b.expect("SAVED")
        check("GYRO incomplet, hachage invalide, nombre non fini non retransmis", not b.take("GYRO"), str(b.lines))
        # Interrupteurs a IA On/Off (NOTES 6.35) : seuls les joueurs dans la meme visite recoivent le signal.
        b.take("MTX")
        a.take("MTX")
        a.send(MTX)
        b.send(MTX)
        b.expect("MTX 1 " + MTX[4:])
        a.expect("MTX 2 " + MTX[4:])
        a.send("SWAI 1a2b3c4d 1 9")
        got = b.expect("SWAI")
        check("interrupteur IA retransmis avec l'identifiant et la carte", got == "SWAI 1 1a2b3c4d 1 9 MainField", got)
        for bad in ("SWAI 1a2b3c4d 2 9", "SWAI zz 1 9", "SWAI 1a2b3c4d 1", "SWAI 0 1 9", "SWAI 123456789 0 9",
                    "SWAI 1a2b3c4d 1 0", "SWAI 1a2b3c4d 1 -5", "SWAI 1a2b3c4d 1 2147483648", "SWAI 1a2b3c4d 1 1_0",
                    "SWAI 1a2b3c4d 1 +9"):
            a.send(bad)
        a.send("SAVED 19")
        b.expect("SAVED")
        check("SWAI hors de 0/1, hachage nul ou invalide non retransmis", not b.take("SWAI"), str(b.lines))
        dungeon = f"{MTX_MATRIX} 0 MainFieldDungeon/RemainsWater"
        b.send(dungeon)
        a.expect("MTX 2 " + dungeon[4:])
        a.send("SWAI 7c8019ae 1 257\nSAVED 20")
        b.expect("SAVED 1 20")
        check("minuterie de Ruta : le joueur sur une autre carte ne recoit pas l'impulsion", not b.take("SWAI"))
        b.send(MTX + "\nSTATE")
        b.expect("STATEEND")
        check("minuterie de Ruta : aucune impulsion rejouee a l'arrivee sur la carte", not b.take("SWAI"))
        a.take("MTX")
        a.send(MTX)
        b.expect("MTX 1 ")
        b.send(MTX)
        a.expect("MTX 2 ")
        a.send("KAGO 1")
        got = b.expect("KAGO")
        check("effet visuel de Revali retransmis avec l'identifiant", got == "KAGO 1 1", got)
        b.send("KAGO 2")
        got = a.expect("KAGO")
        check("effet visuel d'Urbosa retransmis dans l'autre sens", got == "KAGO 2 2", got)
        a.send("KAGO 6")
        got = b.expect("KAGO")
        check("bouclier de Daruk à trois charges retransmis", got == "KAGO 1 6", got)
        a.send("KAGO 3")
        got = b.expect("KAGO")
        check("extinction du bouclier de Daruk retransmise", got == "KAGO 1 3", got)
        for bad in ("KAGO 0", "KAGO 7", "KAGO 1 2", "KAGO Wind", "KAGO +1"):
            a.send(bad)
        a.send("SAVED 20")
        b.expect("SAVED")
        check("KAGO invalide non retransmis", not b.take("KAGO"), str(b.lines))
        a.send("GIFT Weapon_Sword_001 1800")
        line = b.expect("GIFT")
        check("don d'arme retransmis avec l'identifiant", line == "GIFT 1 Weapon_Sword_001 1800", line)
        a.send("GIFT Weapon_Sword_001 1800 80000001 44")
        line = b.expect("GIFT")
        check("don d'arme avec son bonus retransmis tel quel", line == "GIFT 1 Weapon_Sword_001 1800 80000001 44", line)
        a.send("GDRP 3 Weapon_Sword_001 -2899.50 314.10 -560.20 1800")
        line = b.expect("GDRP")
        check("objet lache au sol retransmis avec l'identifiant et la carte",
              line == "GDRP 1 3 Weapon_Sword_001 -2899.50 314.10 -560.20 1800 0 0 MainField", line)
        a.send("GDRP 4 Weapon_Sword_001 nan 314.10 -560.20 1800")
        a.send("GDRP 4 ../x 1.0 2.0 3.0 1")
        a.send("GPCK 3 1")
        line = b.expect("GPCK")
        check("GDRP a position non finie ou nom invalide non retransmis", not b.take("GDRP"), str(b.lines))
        check("objet ramasse retransmis avec l'identifiant", line == "GPCK 1 3 1", line)
        a.send("GDRP 5 Weapon_Sword_001 1.00 2.00 3.00 1800 80000001 44")
        line = b.expect("GDRP")
        check("le bonus de l'objet precede la carte",
              line == "GDRP 1 5 Weapon_Sword_001 1.00 2.00 3.00 1800 80000001 44 MainField", line)
        a.send("GDRP 8 Weapon_Sword_001 1.00 2.00 3.00 1800 80000001")
        line = b.expect("GDRP")
        check("un bonus partiel de la version 7 garde sa place avant la carte",
              line == "GDRP 1 8 Weapon_Sword_001 1.00 2.00 3.00 1800 80000001 0 MainField", line)
        a.send("GPCK 5 1 1")
        line = b.expect("GPCK")
        check("objet detruit (raison 1) retransmis", line == "GPCK 1 5 1 1", line)
        a.send("GPCK 5 1 1 9")
        a.send("GPCK 6 1 x")
        a.send("MEAL 2")
        b.expect("MEAL")
        check("GPCK trop long ou raison non entiere non retransmis", not b.take("GPCK"), str(b.lines))
        a.send("MEAL 8")
        line = b.expect("MEAL")
        check("repas partage retransmis avec l'identifiant", line == "MEAL 1 8", line)
        a.send("EAS 52859ed1 Attack_Swing_01")
        line = b.expect("EAS")
        check("animation d'ennemi retransmise avec le creneau implicite", line == "EAS 1 52859ed1 Attack_Swing_01 0 MainField", line)
        a.send("EAS 52859ed1 QuickTurn 1")
        line = b.expect("EAS")
        check("animation d'ennemi du creneau 1 retransmise avec son creneau", line == "EAS 1 52859ed1 QuickTurn 1 MainField", line)
        a.send("EAS 52859ed1 QuickTurn x")
        a.pump(0.6)
        check("animation d'ennemi au creneau invalide non retransmise", not b.take("EAS"), str(b.lines))
        # Audit Codex 2026-11-16 : octet non ASCII (le relais plantait a l'envoi), ligne trop longue
        # (la fin etait lue par le plugin comme une ligne a part), compteur de jours enorme.
        a.sock.sendall(b"PAD 0 \xff 0 0 1\n")
        a.sock.sendall(b"PAD 0 1 0 0 " + b"X" * 499 + b"DENY\n")
        a.send("TIME 100.0 " + "9" * 309 + " 0")
        a.pump(0.6)
        b.pump(0.6)
        check("PAD non ASCII ou trop long non retransmis", not b.take("PAD"), str(b.lines))
        a.send("MEAL 4")
        line = b.expect("MEAL")
        check("relais toujours en marche apres des lignes invalides", line == "MEAL 1 4", line)
        a.send("ACT 3")
        line = b.expect("ACT")
        check("action du joueur retransmise avec l'identifiant", line == "ACT 1 3", line)
        a.send("DEMO Demo025_0 Demo025_0")
        line = b.expect("DEMO")
        check("cinematique retransmise avec l'identifiant", line == "DEMO 1 Demo025_0 Demo025_0", line)
        a.send("TALK Find_Impa Finish_Npc_Kakariko005_Talk")
        line = b.expect("TALK")
        check("conversation de PNJ retransmise avec l'identifiant",
              line == "TALK 1 Find_Impa Finish_Npc_Kakariko005_Talk", line)
        a.send("TALK Find_Impa bad-entry")
        a.send("TALK Npc_Kakariko001 Talk")
        line = b.expect("TALK")
        check("conversation au nom invalide rejetee", line == "TALK 1 Npc_Kakariko001 Talk", line)
        a.send("DROT bb510a4c 0.43633")
        line = b.expect("DROT")
        check("inclinaison de Creature divine retransmise avec l'identifiant", line == "DROT 1 bb510a4c 0.43633", line)
        a.send("DROT bb510a4c 0.43633 2")
        line = b.expect("DROT")
        check("inclinaison avec drapeaux d'etat retransmise", line == "DROT 1 bb510a4c 0.43633 2", line)
        a.send("DROT bb510a4c nan")
        a.send("DROT 123456789 0.1")
        a.pump(0.6)
        check("inclinaison invalide (angle non fini, hachage trop long) non retransmise", not b.take("DROT"), str(b.lines))
        a.send(MTX)
        b.expect("MTX 1 ")
        b.send(MTX)
        a.expect("MTX 2 ")
        a.send("EDST e0fd0fdd 11.25")
        line = b.expect("EDST")
        check("distance du joueur qui suit retransmise avec l'identifiant", line == "EDST 1 e0fd0fdd 11.25 MainField", line)
        a.send("EDST e0fd0fdd inf")
        a.send("EDST zz 3")
        a.pump(0.6)
        check("distance invalide (non finie, hachage invalide) non retransmise", not b.take("EDST"), str(b.lines))
        # Arbitrage du role des ennemis (NOTES 6.00) : le plus proche fait foi, avec 2 m de marge.
        def rest(seconds):
            # Les vrais jeux envoient leur pose a 10 Hz. Sans pose pendant SCENE_POSE_LIFETIME (3 s), le relais
            # redemarre la scene du joueur et invalide son bail : l'arbitre changeait alors de main selon le timing.
            end = time.monotonic() + seconds
            while time.monotonic() < end:
                a.send(MTX)
                b.send(MTX)
                time.sleep(min(0.4, max(0.0, end - time.monotonic())))
        rest(0.1)
        # Numeros de bail : un compteur commun du serveur (un autre ennemi a deja pu en prendre).
        a.send("EDST cafe0001 20.0")
        line = b.expect("EOWN 1 cafe0001")
        n1 = int(line.split()[3])
        check("arbitre : un seul joueur annonce l'ennemi, il fait foi", line.startswith("EOWN 1 cafe0001 "), line)
        b.take("EOWN")
        check("arbitre : le bail est aussi envoye a celui qui le recoit", a.expect("EOWN 1 cafe0001") == line)
        b.send("EDST cafe0001 19.0")
        b.pump(0.4)
        check("arbitre : l'autre plus pres de 1 m seulement ne prend pas la main", not b.take("EOWN 2 cafe0001"), str(b.lines))
        b.send("EDST cafe0001 10.0")
        b.pump(0.4)
        check("arbitre : bail garde 1,5 s par son proprietaire a jour (NOTES 6.10), meme si l'autre est bien plus pres",
              not b.take("EOWN 2 cafe0001"), str(b.lines))
        rest(1.3)
        a.send("EDST cafe0001 20.0")  # le proprietaire reste a jour
        b.send("EDST cafe0001 10.0")
        line = b.expect("EOWN 2 cafe0001")
        n2 = int(line.split()[3])
        check("arbitre : apres ce delai, l'autre plus pres de 10 m prend la main (numero plus grand)", n2 > n1, line)
        a.send("EDST cafe0001 9.0")
        b.pump(0.4)
        check("arbitre : retour seulement au-dela de la marge (9 m contre 10 m : rien de nouveau)",
              not [l for l in b.take("EOWN 1 cafe0001") if int(l.split()[3]) > n2], str(b.lines))
        rest(1.3)
        b.send("EDST cafe0001 10.0")
        a.send("EDST cafe0001 5.0")
        line = b.expect("EOWN 1 cafe0001 ")
        n3 = int(line.split()[3])
        check("arbitre : 5 m contre 10 m, la main revient", n3 > n2 and line.endswith(" MainField"), line)
        b.take("EOWN")
        rest(1.2)
        line = b.expect("EOWN 1 cafe0001")
        check("arbitre : bail rappele chaque seconde", line == f"EOWN 1 cafe0001 {n3} MainField", line)
        # Essai aim2 : pas de passage de main pendant une teleportation du proprietaire (Fleau reste invisible).
        a.send("EAS cafe0001 Warp_Disappear 0")
        rest(1.6)
        a.send("EDST cafe0001 20.0")
        b.send("EDST cafe0001 5.0")
        b.pump(0.4)
        check("arbitre : main gardee pendant « Warp_Disappear » du proprietaire, meme 15 m plus loin",
              not [l for l in b.take("EOWN 2 cafe0001")], str(b.lines))
        a.send("EAS cafe0001 Warp_Appear 0")
        b.pump(0.2)
        a.send("EDST cafe0001 20.0")
        b.send("EDST cafe0001 5.0")
        line = b.expect("EOWN 2 cafe0001 ")
        check("arbitre : apres la reapparition, le plus proche prend la main", int(line.split()[3]) > n3, line)
        rest(1.6)
        a.send("EDST cafe0001 5.0")
        b.send("EDST cafe0001 20.0")
        b.expect("EOWN 1 cafe0001 ")
        a.take("EOWN")
        b.take("EOWN")
        b.take("EAS")   # annonces de teleportation retransmises (verifiees plus bas pour les noms invalides)
        # NOTES 6.11 : distances calculees par le serveur (position des joueurs, position de l'ennemi annoncee par
        # son proprietaire). B annonce 40 m (copie en retard), mais sa position le met a 10 m, contre 30 m pour A.
        pose_a = "MTX 1 0 0 30 0 1 0 0 0 0 1 0 0 MainField"
        pose_b = "MTX 1 0 0 10 0 1 0 0 0 0 1 0 0 MainField"
        a.send(pose_a)
        b.send(pose_b)
        # TCP ne garantit l'ordre que sur une connexion. Attendre la diffusion
        # des deux poses avant de comparer les distances calculees par le relais.
        b.expect("MTX 1 " + pose_a[4:])
        a.expect("MTX 2 " + pose_b[4:])
        enemy0 = "1 0 0 0 0 1 0 0 0 0 1 0"
        a.send(f"EMTX cafe0002 5.0 {enemy0}")
        line = b.expect("EOWN 1 cafe0002")
        check("arbitre (distances du serveur) : le premier qui annonce l'ennemi fait foi", line.startswith("EOWN 1 cafe0002 "), line)
        time.sleep(1.6)
        a.send(pose_a)
        b.send(pose_b)
        b.expect("MTX 1 " + pose_a[4:])
        a.expect("MTX 2 " + pose_b[4:])
        a.send(f"EMTX cafe0002 5.0 {enemy0}")
        b.send("EDST cafe0002 40.0")
        line = b.expect("EOWN 2 cafe0002")
        check("arbitre (distances du serveur) : B a 10 m prend la main malgre ses 40 m annonces", line.startswith("EOWN 2 cafe0002 "), line)
        a.pump(0.3)
        a.take("EOWN")
        b.take("EOWN")
        a.send("EAS 52859ed1 nom;invalide")
        a.pump(0.6)
        check("animation d'ennemi au nom invalide non retransmise", not b.take("EAS"), str(b.lines))

        # Drapeaux : premiere annonce retransmise, doublon ignore, valeur 0 ignoree.
        a.send("FLAG 6ca64187 1")
        check("drapeau nouveau retransmis", b.expect("FLAG") == "FLAG 1 6ca64187 1")
        b.send("FLAG 6ca64187 1")
        b.send("FLAG 0000beef 0")
        a.pump(0.6)
        check("doublon et valeur 0 non retransmis", not a.take("FLAG"), str(a.lines))

        # Horloge : le premier qui annonce devient la reference ; l'autre est ignore.
        a.send("TIME 100.5 3 0")
        check("heure de la reference redistribuee sous l'identifiant 0", b.expect("TIME") == "TIME 0 100.5 3 0")
        b.send("TIME 50.0 1 0")
        a.pump(0.6)
        check("heure d'un autre joueur non redistribuee", not a.take("TIME"), str(a.lines))

        # Pilote : hors numerotation, pas de BYE a son depart.
        p = Fake(port)
        p.send("PILOT")
        time.sleep(0.4)
        c = Fake(port)
        check("le pilote ne prend pas d'identifiant de joueur (J3 = 3)", c.pid == 3, str(c.pid))
        p.send("PAD 2 1 0 0 200")
        line = b.expect("PAD")
        check("commande de manette du pilote remise a sa cible seulement", line.split()[2:] == ["1", "0", "0", "200"], line)
        a.pump(0.3)
        check("... et pas aux autres", not a.take("PAD"))
        p.close()
        a.pump(0.6)
        check("depart du pilote non annonce", not a.take("BYE"), str(a.lines))

        a.send(MTX)
        c.expect("MTX 1 ")
        b.send(MTX)
        c.expect("MTX 2 ")
        c.send(MTX)
        a.expect("MTX 3 ")
        a.send(shatter)
        a.send("HP 9 16")
        c.expect("HP 1 ")
        check("destruction de glace reservee au proprietaire dans la carte commune",
              b.expect("ICEX 1 ") == "ICEX 1 " + shatter[5:] and not c.take("ICEX "), str(c.lines))

        # Etat complet pour un joueur qui entre en jeu.
        c.send("STATE")
        flag = c.expect("FLAG")
        t = c.expect("TIME")
        end = c.expect("STATEEND")
        check("etat complet : drapeau, heure, fin", (flag, t, end) == ("FLAG 0 6ca64187 1", "TIME 0 100.5 3 0", "STATEEND 1"),
              f"{flag} | {t} | {end}")

        # La reference de l'heure part : BYE, puis le suivant qui annonce prend le relais.
        a.close()
        check("depart de J1 annonce", b.expect("BYE") == "BYE 1")
        b.take("TIME"); c.take("TIME")
        b.send("TIME 200.0 4 0")
        check("releve de l'horloge : J2 devient la reference", c.expect("TIME") == "TIME 0 200.0 4 0")
        c.send("TIME 10.0 1 0")
        b.pump(0.6)
        check("... et J3, en retard, n'est pas ecoute", not b.take("TIME"), str(b.lines))

        # Un joueur en pause ne retient pas les autres : le plus avance fait avancer l'heure.
        c.send("TIME 201.0 4 0")
        check("un joueur plus avance fait avancer l'heure de la session", b.expect("TIME") == "TIME 0 201.0 4 -1")
        b.send("TIME 200.5 4 0")
        # J2, joueur de reference pour la meteo, est en retard : J3 recoit sa meteo avec l'heure de la session.
        check("... et l'ancien meneur, reste en arriere, ne la fait pas reculer", c.expect("TIME") == "TIME 0 201.0 4 0", str(c.lines))
        b.send("TIME 2.0 5 0 123.4")
        check("passage de minuit, et minuteur de lune de sang transmis tel quel", c.expect("TIME") == "TIME 0 2.0 5 0 123.4")

        # Minuteur de lune de sang : le plus avance des joueurs en ligne, donne aussi au meneur de l'heure.
        c.send("TIME 1.0 5 0 500.0")        # J3 en retard pour l'heure, en avance pour le minuteur
        b.pump(0.6)
        check("un joueur en retard n'impose pas son heure, meme avec un minuteur plus avance", not b.take("TIME"), str(b.lines))
        b.send("TIME 3.0 5 0 124.0")
        check("le minuteur redistribue est le plus avance de la session", c.expect("TIME") == "TIME 0 3.0 5 0 500.0")
        check("... et le meneur de l'heure le recoit aussi", b.expect("TIME") == "TIME 0 3.0 5 -1 500.0")
        b.send("TIME 3.5 5 0 499.0")
        c.expect("TIME")
        b.pump(0.6)
        check("... mais plus une fois son minuteur a jour", not b.take("TIME"), str(b.lines))

        # Meteo : celle du joueur de plus petit identifiant (J2), jamais celle d'un autre.
        b.send("TIME 4.0 5 2 499.0")
        check("meteo du joueur de reference redistribuee", c.expect("TIME") == "TIME 0 4.0 5 2 500.0")
        c.send("TIME 4.5 5 7 500.0")
        check("la meteo d'un autre joueur n'est pas redistribuee (-1 pour la reference)", b.expect("TIME") == "TIME 0 4.5 5 -1 500.0")
        b.send("TIME 4.2 5 3 500.0")
        check("reference en retard sur l'heure : sa meteo passe quand meme", c.expect("TIME") == "TIME 0 4.5 5 3 500.0")

        # Climat (protocole v3) : celui de la reference meteo accompagne sa meteo ; jamais celui d'un autre.
        b.send("TIME 4.6 5 2 500.0 7")
        line = c.expect("TIME")
        check("climat de la reference meteo transmis avec sa meteo", line == "TIME 0 4.6 5 2 500.0 7", line)
        c.send("TIME 4.7 5 3 500.0 9")
        line = b.expect("TIME")
        check("... la reference ne recoit pas de climat (ni celui d'un autre joueur)", line == "TIME 0 4.7 5 -1 500.0", line)

        # Drapeaux « lune de sang » : retenus, donnes dans l'etat, oublies a leur remise a zero.
        b.send("FLAGR aaaa0001 1")
        check("drapeau de lune de sang retransmis", c.expect("FLAGR") == "FLAGR 2 aaaa0001 1")
        c.send("STATE")
        got = c.expect("FLAGR")
        end = c.expect("STATEEND")
        check("... et present dans l'etat complet", (got, end) == ("FLAGR 0 aaaa0001 1", "STATEEND 2"), f"{got} | {end}")
        c.take("FLAG"); c.take("TIME")
        b.send("FLAGR aaaa0001 0")
        c.pump(0.6)
        check("sa remise a zero n'est pas imposee aux autres", not c.take("FLAGR"), str(c.lines))
        c.send("STATE")
        end = c.expect("STATEEND")
        check("... mais le serveur l'oublie", end == "STATEEND 1" and not c.take("FLAGR"), f"{end} {c.lines}")
        c.take("FLAG"); c.take("TIME")

        # Vie des ennemis : retransmise, gardee pour l'etat complet, oubliee a la lune de sang.
        # Confirmer les deux poses de cette étape : une pose J3 du scénario
        # précédent peut encore être dans la file de J2.
        b.send(f"{MTX_MATRIX} 4 MainField")
        c.expect(f"MTX 2 {MTX_MATRIX[4:]} 4 MainField")
        c.send(f"{MTX_MATRIX} 5 MainField")
        b.expect(f"MTX 3 {MTX_MATRIX[4:]} 5 MainField")
        b.send("LIFE 52859ed1 8")
        check("vie d'ennemi retransmise", c.expect("LIFE") == "LIFE 2 52859ed1 8 MainField")
        c.send("LIFE 52859ed1 3")
        check("... dans les deux sens", b.expect("LIFE") == "LIFE 3 52859ed1 3 MainField")
        c.send("STATE")
        got = c.expect("LIFE")
        c.expect("STATEEND")
        check("derniere vie annoncee donnee dans l'etat complet", got == "LIFE 0 52859ed1 3 MainField", str(got))
        c.take("FLAG"); c.take("TIME")
        b.send("FLAGR aaaa0002 1")
        c.expect("FLAGR")
        b.send("FLAGR aaaa0002 0")
        c.pump(0.4)
        c.send("STATE")
        c.expect("STATEEND")
        check("... et oubliee apres une lune de sang", not c.take("LIFE"), str(c.lines))
        c.take("FLAG"); c.take("TIME"); c.take("FLAGR")

        # Lignes invalides : le relais ne tombe pas et continue de servir les autres.
        z = Fake(port)
        junk = [b"\xff\xfe\x00garbage", b"MTX a b c d e f g h i j k l", b"TIME x y z", b"TIME 1 2", b"FLAG zz 1",
                b"FLAGR 1", b"LIFE q 3", b"WPN 1", b"PAD", b"PAD 1 2 3 4 5 6 7", b"GIFT", b"VERX", b"AUTH",
                b"TIME 1e999 1 0 nan inf", b"EMTX " + b"1 " * 14, b" ", b""]
        z.sock.sendall(b"\n".join(junk) + b"\n")
        time.sleep(0.3)
        b.send(MTX)
        line = c.expect("MTX")
        check("lignes invalides ou binaires : le relais continue de servir", line.startswith("MTX 2 "), line)
        z.close()
        y = Fake(port)
        try:
            y.sock.sendall(b"X" * 200000)
        except OSError:
            pass
        cut = y.closed(3.0)
        check("plus de 64 Ko sans fin de ligne : liaison fermee", cut, str(y.lines[:3]))
        y.close()
        b.send(MTX)
        line = c.expect("MTX")
        check("... et le relais tourne toujours", line.startswith("MTX 2 "), line)
        c.take("BYE"); b.take("BYE"); c.take("TIME"); b.take("TIME")

        # Un joueur qui revient reprend le plus petit identifiant libre.
        a2 = Fake(port)
        check("identifiant libere repris (1)", a2.pid == 1, str(a2.pid))

        # Memoire sur disque, relue par un relais relance.
        time.sleep(6.0)
        with open(state, encoding="utf-8") as f:
            saved = json.load(f)
        check("memoire ecrite sur disque", saved.get("flags") == ["6ca64187"], str(saved))
        for x in (a2, b, c):
            x.close()
        relay.kill()
        relay.wait()
        port2 = free_port()
        relay = start_relay(port2, state)
        time.sleep(0.3)
        d = Fake(port2)
        d.send("STATE")
        check("memoire relue apres redemarrage", d.expect("FLAG") == "FLAG 0 6ca64187 1")
        end = d.expect("STATEEND")
        d.pump(0.3)
        check("heure de la session relue apres redemarrage", d.take("TIME") == ["TIME 0 4.7 5 -1 500.0"] and end == "STATEEND 1", str(d.lines))
        d.close()

        # Essai de latence : chaque ligne envoyee est retardee, l'ordre est garde.
        relay.kill()
        relay.wait()
        port3 = free_port()
        relay = start_relay(port3, os.path.join(tmp, "lag.json"), "--lag", "300", "--jitter", "200")
        time.sleep(0.3)
        e = Fake(port3)
        f2 = Fake(port3)
        t0 = time.time()
        for i in range(5):
            e.send(f"MTX 1 0 0 {i} 0 1 0 0 0 0 1 0 0 MainField")
        got = [f2.expect("MTX", 3.0) for _ in range(5)]
        delay = time.time() - t0
        order = [l.split()[5] for l in got]
        check("--lag 300 : lignes retardees d'au moins 0,3 s", delay >= 0.28, f"{delay:.3f} s")
        check("... et --jitter ne change pas leur ordre", order == ["0", "1", "2", "3", "4"], str(order))

        elsewhere = f"{MTX_MATRIX} 0 CDungeon/Dungeon061"
        f2.send(MTX)
        e.expect("MTX 2 ")
        effects = ("FIRE 0 10 20 30 MainField", "HROT 3993a07b -0.5 -0.2 MainField", "ICEX 2 2 5 MainField",
                   "GDRP 7 Weapon_Sword_001 10 20 30 1800", "KAGO 1", "SWAI 7c8019ae 1 257",
                   "EAS cafe0061 QuickTurn 1", "LIFE cafe0061 12", f"EMTX cafe0061 5.0 {MTX_MATRIX[4:]}")
        effect_prefixes = tuple(line.split(" ", 1)[0] + " " for line in effects)
        for line in (*effects, "EDST cafe0061 5.0", "HP 9 16"):
            e.send(line)
        time.sleep(0.1)  # la file est alimentee, aucune ligne retardee ne peut encore etre ecrite
        f2.send(elsewhere)
        e.expect("MTX 2 ")
        f2.expect("HP 1 9 16")
        scoped = (*effect_prefixes, "EDST ", "EOWN ")
        stale = [line for prefix in scoped for line in f2.take(prefix)]
        check("--lag : le changement de carte du destinataire annule les messages spatiaux en file", not stale, str(stale))

        f2.send(MTX)
        e.expect("MTX 2 ")
        for line in (*effects, elsewhere, MTX, "HP 10 16"):
            e.send(line)
        f2.expect("HP 1 10 16")
        stale = [line for prefix in effect_prefixes for line in f2.take(prefix)]
        check("--lag : un aller-retour de la source annule les effets de son ancienne visite", not stale, str(stale))

        for line in effects:
            e.send(line)
        e.send("HP 11 16")
        f2.expect("HP 1 11 16")
        received = [line for prefix in effect_prefixes for line in f2.take(prefix)]
        expected = ["FIRE 1 0 10 20 30 MainField", "HROT 1 3993a07b -0.5 -0.2 MainField", "ICEX 1 2 2 5 MainField",
                    "GDRP 1 7 Weapon_Sword_001 10 20 30 1800 0 0 MainField", "KAGO 1 1",
                    "SWAI 1 7c8019ae 1 257 MainField",
                    "EAS 1 cafe0061 QuickTurn 1 MainField", "LIFE 1 cafe0061 12 MainField",
                    f"EMTX 1 cafe0061 5.0 {MTX_MATRIX[4:]} MainField"]
        check("--lag : les effets de la nouvelle visite sont livres dans la carte commune", received == expected, str(received))

        e.send("FLAG 01234567 1")
        f2.expect("FLAG ")
        f2.send(MTX + "\nSTATE")
        time.sleep(0.1)  # la reponse au STATE est en file et le retard n'est pas encore ecoule
        f2.send(elsewhere)
        flag = f2.expect("FLAG ")
        f2.expect("STATEEND")
        lives = f2.take("LIFE ")
        check("--lag : le changement de carte invalide les PV en attente de STATE et conserve FLAG",
              not lives and flag == "FLAG 0 01234567 1", str(lives))
        e.close()
        f2.close()

        # Mot de passe de session (protocole v4) : defi + SHA-256, jamais le mot de passe en clair.
        relay.kill()
        relay.wait()
        port4 = free_port()
        pw = "sel-de-test-" + "x" * 50   # plus de 55 octets avec le defi : empreinte sur deux blocs
        relay = start_relay(port4, os.path.join(tmp, "pw.json"), "--password", pw)
        time.sleep(0.3)
        g = Fake(port4, password=pw)
        check("mot de passe juste : WELCOME", g.expect("WELCOME") == "WELCOME")
        h = Fake(port4)
        g.send(MTX)
        h.pump(0.5)
        check("... un jeu qui n'a pas encore repondu au defi ne recoit rien de la session", not h.take("MTX"), str(h.lines))
        h.send(f"AUTH {digest(h.challenge, pw)}")
        h.expect("WELCOME")
        g.send(MTX)
        line = h.expect("MTX")
        check("... puis recoit la session une fois entre", line == "MTX 1 " + MTX[4:], line)
        bad = Fake(port4, password="mauvais")
        refused = bad.closed()
        check("mauvais mot de passe : DENY et liaison fermee", refused and "DENY" in bad.lines and "WELCOME" not in bad.lines, str(bad.lines))
        bad.close()
        replay = Fake(port4)
        replay.send(f"AUTH {digest(g.challenge, pw)}")   # reponse valable pour un autre defi
        refused = replay.closed()
        check("reponse rejouee d'une autre connexion refusee (DENY)", refused and "DENY" in replay.lines, str(replay.lines))
        replay.close()
        sneak = Fake(port4)
        sneak.send(MTX)
        refused = sneak.closed()
        g.pump(0.4)
        h.pump(0.1)
        check("etat envoye sans repondre au defi : DENY, rien ne passe",
              refused and "DENY" in sneak.lines and not g.take("MTX") and not h.take("MTX") and not g.take("BYE"), f"{sneak.lines} {g.lines}")
        sneak.close()
        pil = Fake(port4, version=None)
        pil.send("PILOT")
        check("outil de test sans reponse au defi refuse aussi", pil.closed() and "DENY" in pil.lines, str(pil.lines))
        pil.close()
        pil = Fake(port4, version=None, password=pw)
        pil.expect("WELCOME")
        pil.send("PILOT")
        time.sleep(0.2)
        pil.send(f"PAD {h.pid} 1 0 0 200")
        line = h.expect("PAD")
        check("outil de test avec le mot de passe : ses commandes passent", line.split()[2:] == ["1", "0", "0", "200"], line)
        pil.close()
        g.close()
        h.close()
    finally:
        relay.kill()
        relay.wait()

    robustness_tests(tmp, check)
    resume_tests(tmp, check)
    life_scene_tests(check)
    endurance_tests(check)
    ruta_telemetry_tests(check)
    ruta_release_tests(tmp, check)
    ledger_tests(tmp, check)
    ledger_four_tests(tmp, check)
    nickname_tests(check)
    player_limit_tests(check)
    encounter_tests(check)
    encounter_four_tests(check)
    drop_four_tests(check)
    life_prev_tests(check)
    saved_four_tests(check)
    encounter_visit_tests(check)
    encounter_progress_tests(check)
    beast_eye_tests(check)
    beast_eye_delay_tests(check)
    dialogue_line_tests(check)
    dialogue_read_tests(check)
    dialogue_resume_tests(check)

    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)} / {len(results)} essais passes")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
