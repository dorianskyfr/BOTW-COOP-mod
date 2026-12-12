"""Adaptation locale de la distribution des rôles au retour de Ruta (BOTW 1.9.0).

Le jeu choisit ce fichier seulement pour le placement Prince01, après la
libération de Ruta et avant la fin de la quête. Le chemin du jeu est préservé.
Ne pas redistribuer le résultat. Aucune sauvegarde ouverte.
"""
import argparse
import hashlib
import io
import math
from pathlib import Path

NAME = "Demo344_4"
GUEST = "botw-coop-ruta.sbeventpack"
FILE = "Event/" + NAME + ".sbeventpack"
FLOW = "EventFlow/" + NAME + ".bfevfl"
SOURCE = "f9a866e5a3bf359c92a615348d0ea510b56259f0b88dfd19477e983dfe073790"


def bind_guest(raw):
    token = b"\x08\x00Prince03\x00"
    if raw.count(token) != 71 or raw.count(b"Prince03") != 71 or b"Prince01" in raw:
        raise ValueError("liens de Sidon inattendus")
    return raw.replace(token, b"\x08\x00Prince01\x00")


def write_flow(flow):
    stream = io.BytesIO()
    if not flow.write(stream):
        raise ValueError("écriture de la scène impossible")
    return stream.getvalue()


def guest_flow(raw):
    """Le premier placement de Sidon ne possède pas le lien PrinceHandshake."""
    import evfl
    from evfl.common import StringHolder
    from evfl.util import make_rindex
    scene = evfl.EventFlow()
    scene.read(bind_guest(raw))
    if scene.name != NAME or scene.flowchart.name != NAME or len(scene.flowchart.events) != 308:
        raise ValueError("événement incompatible")
    moves = [e.data for e in scene.flowchart.events
             if isinstance(e.data, evfl.ActionEvent) and str(e.data.actor_action.v) == "Demo_MoveToAnchor"
             and str(e.data.actor.v.identifier) == "Npc_ZoraB001[Prince01]"
             and e.data.params.data.get("AnchorUniqueName") == "PrinceHandshake"]
    if len(moves) != 1:
        raise ValueError("destination de Sidon inattendue")
    move = moves[0]
    warp = StringHolder("Demo_WarpToActor")
    move.actor.v.actions.append(warp)
    move.actor_action = make_rindex(warp)
    # DestinationAnchor 78c5fcd8 de I-4, orientation en degrés. Link ne change pas de place.
    move.params.data = dict(IsWaitFinish=True, ActorName="", RotToVec3f=False, GameDataVec3fRotDir="",
                            DestinationX=3335.94019, DestinationY=270.161987, DestinationZ=-541.960693,
                            DirectionY=math.degrees(-1.22))
    # La table native réserve la taille de l'original. Les noms internes des
    # nœuds sont libres, les connexions du graphe utilisent des indices.
    compact = evfl.EventFlow()
    compact.read(write_flow(scene))
    prince = next(a for a in compact.flowchart.actors if str(a.identifier) == "Npc_ZoraB001[Prince01]")
    prince.actions.remove(next(q for q in prince.actions if str(q) == "Demo_MoveToAnchor"))
    for event in compact.flowchart.events:
        if 1 <= int(event.name[5:]) <= 50:
            event.name = "E" + event.name[5:]
    return write_flow(compact)


def generate(romfs, out):
    import oead
    original = (romfs / FILE).read_bytes()
    if hashlib.sha256(original).hexdigest() != SOURCE:
        raise ValueError("scène incompatible, version Switch 1.9.0 attendue")
    raw = oead.yaz0.decompress(original)
    archive = oead.Sarc(raw)
    native = bytes(archive.get_file(FLOW).data)
    guest = guest_flow(native)
    if len(guest) > len(native):
        raise ValueError("graphe trop grand pour la réserve du jeu")
    writer = oead.SarcWriter.from_sarc(archive)
    # La scène charge directement ses animations et caméras depuis la SARC.
    # L'alignement du conteneur Yaz0 ne fixe pas celui de ses sous-fichiers.
    writer.set_min_alignment(256)
    writer.files[FLOW] = guest
    _, updated = writer.write()
    if len(updated) != len(raw):
        raise ValueError("taille de l'archive inattendue")
    check = oead.Sarc(updated)
    for f in archive.get_files():
        expected = guest if f.name == FLOW else bytes(f.data)
        if bytes(check.get_file(f.name).data) != expected:
            raise ValueError(f"différence inattendue dans {f.name}")
    event = out / GUEST
    payload = oead.yaz0.compress(updated, data_alignment=256)
    out.mkdir(parents=True, exist_ok=True)
    with event.open("xb") as target:
        target.write(payload)
    print(f"{event} SHA-256 {hashlib.sha256(payload).hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("romfs", type=Path, help="fichiers extraits du jeu personnel")
    parser.add_argument("out", type=Path, help="dossier romfs du mod à générer")
    args = parser.parse_args()
    generate(args.romfs, args.out)
