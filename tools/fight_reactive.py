"""Combat reactif contre un ennemi suivi (essai local, build COOP_REMOTE_PAD).

Usage (racine du depot) : python tools/fight_reactive.py <rang> <hash> <duree_s> [observe|rush]
Le joueur garde le verrouillage (ZL, bouclier leve) et frappe (Y) seulement quand l'ennemi
n'est ni en preparation d'attaque, ni en attaque, ni en tir. Toutes les entrees sont des
commandes de manette normales ; aucune vie n'est modifiee.
rush : appui bref sur ZL pour orienter la camera, course sans verrouillage jusqu'a 2,4 m,
deux coups verrouilles, bouclier leve pendant les attaques de l'ennemi a moins de 6 m.
Au-dela de 10 m, course guidee par la position de l'ennemi (camera mesuree), saut et pas de
cote si la distance ne baisse plus pendant 4 s.
bow : sous 38 m, verrouillage ZL puis arc bande (ZL+ZR) et tir ; approche comme rush au-dela.
"""
import math, socket, sys, time
sys.path.insert(0, 'tools')
from pilot import Pilot, STICK

rank, target, duration = int(sys.argv[1]), sys.argv[2], float(sys.argv[3])
observe = len(sys.argv) > 4 and sys.argv[4] == 'observe'
rush = len(sys.argv) > 4 and sys.argv[4] == 'rush'
bow = len(sys.argv) > 4 and sys.argv[4] == 'bow'
ZL, ZR, Y, X = 0x100, 0x200, 0x8, 0x4
shots = 0
DANGER = ('AttackWait', 'Attack', 'Beam', 'Transform', 'Charge', 'Spin')
log = open(f'build/runs/guard_fight_{rank}.log', 'a', encoding='utf-8')

def say(text):
    line = f'{time.strftime("%H:%M:%S")} {text}'
    print(line, flush=True); log.write(line + '\n'); log.flush()

control = Pilot('127.0.0.1', 47800, f'build/runs/guard_fight_{rank}_pilot.log')
control.target = rank
pos, hp, enemy, life, anim = {}, {}, None, None, 'Wait'
anim_at = 0.0
buf = b''
obs = socket.create_connection(('127.0.0.1', 47800))
obs.sendall(b'PILOT\n'); obs.settimeout(0.05)

def pump(seconds):
    global buf, enemy, life, anim, anim_at
    end = time.monotonic() + seconds
    while True:
        try:
            new = obs.recv(65536)
            if not new:
                break
            buf += new
        except (TimeoutError, socket.timeout):
            pass
        while b'\n' in buf:
            raw, buf = buf.split(b'\n', 1)
            p = raw.decode('ascii', 'replace').split()
            if len(p) < 3:
                continue
            if p[0] == 'MTX' and len(p) >= 14:
                pos[int(p[1])] = (float(p[5]), float(p[9]), float(p[13]))
            elif p[0] == 'HP':
                hp[int(p[1])] = int(p[2])
            elif p[0] == 'EMTX' and p[2] == target and len(p) >= 16:
                enemy = (float(p[7]), float(p[11]), float(p[15]))
            elif p[0] == 'EAS' and p[2] == target and p[4] == '0':
                if p[3] != anim:
                    say(f'anim {p[3]}')
                anim, anim_at = p[3], time.monotonic()
            elif p[0] == 'LIFE' and p[2] == target:
                if p[3] != life:
                    say(f'vie ennemi {" ".join(p[1:5])}')
                life = p[3]
            elif p[0] in ('DOWN', 'REVIVE', 'REVIVED') or (p[0] == 'MSG' and 'releve' in raw.decode('utf-8', 'replace')):
                say('evenement ' + raw.decode('utf-8', 'replace')[:120])
        if time.monotonic() >= end:
            break

pump(2.0)
say(f'depart rang={rank} pos={pos.get(rank)} hp={hp} ennemi={enemy} vie={life} anim={anim}')
start = time.monotonic(); last_report = 0; hits = 0; guards = 0; locked = False
tapped = True; best_d, best_at = 1e9, time.monotonic()
while time.monotonic() - start < duration:
    pump(0.08)
    me = pos.get(rank)
    if observe or me is None or enemy is None:
        if time.monotonic() - last_report > 2:
            say(f'obs pos={me} ennemi={enemy} d={None if not (me and enemy) else round(math.dist(me, enemy), 1)} hp={hp} vie={life} anim={anim}')
            last_report = time.monotonic()
        continue
    if hp.get(rank, 1) == 0:
        if locked:
            say('joueur a terre : attente'); locked = False
        time.sleep(0.3); continue
    if life is not None and int(life) <= 0:
        say('ennemi vaincu'); break
    d = math.dist((me[0], me[2]), (enemy[0], enemy[2]))
    danger = any(anim.startswith(k) for k in DANGER)
    if bow and d <= 38 and not anim.startswith('Warp'):
        # Verrouillage (la camera se tourne vers le boss), arc bande sans lacher ZL, puis tir.
        control.pad(buttons=ZL, ms=300)
        control.pad(buttons=ZL | ZR, ms=1400)
        control.pad(buttons=0, ms=150); shots += 1; tapped = True
        time.sleep(0.3)
        if time.monotonic() - last_report > 2:
            say(f'arc d={d:.1f} hp={hp.get(rank)} vie={life} anim={anim} tirs={shots}')
            last_report = time.monotonic()
        continue
    if rush or bow:
        # Verrouille, la marche bouclier leve est trop lente : l'ennemi garde ses distances.
        # Un appui bref sur ZL replace la camera vers l'ennemi, puis Link court sans verrouillage.
        if danger and d < 6:
            control.pad(buttons=ZL, ms=300); guards += 1; tapped = True
        elif d > 10:
            # Hors de portee du verrouillage : ZL ne vise rien et remet la camera derriere Link.
            # Course guidee par la position du boss et la camera mesuree (recalibree apres ZL).
            if tapped or control.cam_forward is None:
                control.calibrate(); tapped = False
            if control.cam_forward is not None:
                lx, ly = control.stick_for(enemy[0] - me[0], enemy[2] - me[2])
                control.pad(lx=lx * STICK, ly=ly * STICK, ms=400)
            # Pas de progression en 4 s : saut pour franchir un rebord, puis pas de cote.
            if d < best_d - 0.5:
                best_d, best_at = d, time.monotonic()
            elif time.monotonic() - best_at > 4:
                say(f'pas de progression a {d:.1f} m : saut et pas de cote')
                control.pad(buttons=X, ly=STICK, ms=300)
                control.pad(lx=STICK if int(time.monotonic()) % 2 else -STICK, ms=600)
                best_d, best_at = d, time.monotonic()
        elif d > 2.4:
            tapped = True
            control.pad(buttons=ZL, ms=120)
            control.pad(ly=STICK, ms=280 if d < 5 else 450)
        else:
            tapped = True
            control.pad(buttons=ZL | Y, ms=120); hits += 1
            time.sleep(0.12)
            control.pad(buttons=ZL | Y, ms=120); hits += 1
            time.sleep(0.2)
        if time.monotonic() - last_report > 2:
            say(f'd={d:.1f} hp={hp.get(rank)} vie={life} anim={anim} coups={hits} gardes={guards}')
            last_report = time.monotonic()
        continue
    if d > 12:
        # Trop loin : marche vers l'ennemi d'apres l'estimation de la camera.
        if control.cam_forward is None:
            control.calibrate()
        lx, ly = control.stick_for(enemy[0] - me[0], enemy[2] - me[2])
        control.pad(lx=lx * STICK, ly=ly * STICK, ms=300); locked = False
    elif not locked:
        control.face(enemy[0], enemy[2], seconds=0.3, speed=0.3)
        control.pad(buttons=ZL, ms=400); locked = True; say(f'verrouillage a {d:.1f} m')
    elif danger:
        control.pad(buttons=ZL, ms=300); guards += 1
    elif d > 2.6:
        control.pad(buttons=ZL, ly=STICK, ms=250)
    else:
        control.pad(buttons=ZL | Y, ms=150); hits += 1
        time.sleep(0.15)
        control.pad(buttons=ZL, ms=300)
    if time.monotonic() - last_report > 2:
        say(f'd={d:.1f} hp={hp.get(rank)} vie={life} anim={anim} coups={hits} gardes={guards}')
        last_report = time.monotonic()
control.pad(buttons=0, ms=100)
say(f'fin coups={hits} tirs={shots} gardes={guards} vie={life} hp={hp}')
