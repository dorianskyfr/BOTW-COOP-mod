"""Ecoute le panneau partenaire d'une instance (desktop_hud_port=) et journalise chaque datagramme.

Usage : python tools/hud_listen.py <port> [--seconds N] [--out fichier]
Chaque ligne : horodatage (s depuis le debut) puis le texte recu (HUD1, HUD2, HUDNAME, HIDE...).
Sert a verifier le panneau a plusieurs partenaires sans le lanceur.
"""
import argparse
import socket
import sys
import time


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("port", type=int)
    parser.add_argument("--seconds", type=float, default=0.0, help="0 = jusqu'a Ctrl+C")
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", args.port))
    sock.settimeout(0.5)
    out = open(args.out, "w", encoding="utf-8") if args.out else sys.stdout
    start = time.monotonic()
    try:
        while args.seconds <= 0 or time.monotonic() - start < args.seconds:
            try:
                data, _ = sock.recvfrom(2048)
            except socket.timeout:
                continue
            text = data.decode("utf-8", "replace").strip()
            for line in text.splitlines():
                out.write(f"{time.monotonic() - start:8.2f} {line}\n")
            out.flush()
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()
        if out is not sys.stdout:
            out.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
