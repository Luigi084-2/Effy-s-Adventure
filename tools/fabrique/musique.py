#!/usr/bin/env python3
"""Fabrique data/musique/*.ogg : partitions (partitions.json) -> MIDI orchestré -> fluidsynth (banque FluidR3, MIT) -> Ogg Vorbis.
Chaque morceau est joué deux fois, la reprise ayant sa propre orchestration, puis coupé pour boucler sans raccord audible."""
import json, os, random, subprocess, sys, tempfile
import mido
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SF = os.environ.get('EFFY_SF2', '/usr/share/sounds/sf2/FluidR3_GM.sf2'); TPB = 480
QUAL = {'': (0,4,7), 'm': (0,3,7), '7': (0,4,7,10), 'm7': (0,3,7,10), 'M7': (0,4,7,11), 'sus4': (0,5,7), 'sus2': (0,2,7), '5': (0,7,12), 'dim': (0,3,6), 'add9': (0,4,7,14), '6': (0,4,7,9), 'm6': (0,3,7,9)}
def note(s, i=0):
    n = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[s[i]]; i += 1
    if i < len(s) and s[i] in '#b': n += 1 if s[i] == '#' else -1; i += 1
    return n, i
def accord(s):
    a, _, b = s.partition('/'); r, i = note(a); return r % 12, QUAL[a[i:]], (note(b)[0] if b else r) % 12
# instruments General MIDI
I = dict(piano=0, celesta=8, glock=9, boite=10, vibra=11, marimba=12, cloches=14, dulcimer=15, nylon=24, acier=25, mute=28, overdrive=29, disto=30, contrebasse=32, basse=33, slap=36, violon=40, alto=41, violoncelle=42, trem=44, pizz=45, harpe=46, timbales=47, cordes=48, cordes2=49, choeur=52, voix=53, trompette=56, cor=60, cuivres=61, hautbois=68, clarinette=71, piccolo=72, flute=73, shaku=77, sifflet=78, ocarina=79, carre=80, scie=81, pad=88, chaud=89, poly=90, verre=92, halo=94, cristal=98, atmos=99, echos=102, banjo=105, shamisen=106, koto=107, fiddle=110, taiko=116, harmonica=22, accordeon=21, orgue=19)
# batterie : grosse caisse, caisse claire, charleston, ouvert, cymbale, tom, bois, shaker, claquement, tambourin, triangle, congas
D = dict(K=36, S=38, H=42, O=46, C=49, T=45, t=41, W=76, w=77, A=70, L=39, M=54, G=81, U=62, u=63, R=51, B=35, F=43)
# (instrument, volume 0-127, panoramique, octave)
P = {
 'titre': dict(passes=[dict(lead=('flute',98,60,0), nappe=('cordes2',62), arp=('harpe',74,'harpe'), basse=('contrebasse',70,'1...5...1...5...'), contre=None),
                       dict(lead=('violon',92,58,0), double=('cor',74,-12), nappe=('cordes',78), arp=('harpe',70,'harpe'), basse=('contrebasse',82,'1...5...1...5...'), contre=('violoncelle',66), batt=('................','C..............G'), bv=52)]),
 'terre': dict(passes=[dict(lead=('clarinette',92,58,0), nappe=('cordes2',44), arp=('nylon',78,'valse'), basse=('contrebasse',74,'1...3...3...'), batt=('....A...A...',), bv=54),
                       dict(lead=('flute',98,60,0), double=('hautbois',60,-12), nappe=('cordes',58), arp=('accordeon',50,'valse'), basse=('contrebasse',80,'1...3...3...'), contre=('pizz',74), batt=('K...M...M...',), bv=54)]),
 'mars': dict(passes=[dict(lead=('voix',88,64,0), nappe=('halo',66), arp=('vibra',72,'cloches'), basse=('basse',72,'1.....1.5.....5.'), batt=('K.......K.......',), bv=60),
                      dict(lead=('ocarina',92,64,0), double=('cordes',62,-12), nappe=('chaud',72), arp=('celesta',74,'cloches'), basse=('basse',80,'1.1.1.5.1.1.b.5.'), batt=('K..A..K.L..A..A.',), bv=64)]),
 'chine': dict(passes=[dict(lead=('shaku',96,60,0), nappe=('cordes2',44), arp=('koto',88,'koto'), basse=('contrebasse',66,'1.......5.......'), batt=('t.......W...W...',), bv=60),
                       dict(lead=('fiddle',82,58,0), double=('flute',64,0), nappe=('cordes',60), arp=('koto',90,'koto'), basse=('contrebasse',76,'1.......5.......'), contre=('dulcimer',58), batt=('t...w...t.w.W...',), bv=66)]),
 'nevada': dict(passes=[dict(lead=('harmonica',84,60,0), nappe=('cordes2',36), arp=('acier',84,'picking'), basse=('contrebasse',74,'1.......5.......'), batt=('....A.......A...',), bv=54),
                        dict(lead=('sifflet',84,60,0), double=('trompette',58,-12), nappe=('cordes',58), arp=('nylon',86,'picking'), basse=('contrebasse',84,'1...5...1...5...'), contre=('cor',52), batt=('K.A.L.A.K.AKL.A.',), bv=62)]),
 'combat': dict(passes=[dict(lead=('trompette',88,60,0), nappe=('cordes',64), arp=('trem',62,'serre'), basse=('basse',92,'1.1b1.1.1.1b1.51'), batt=('K.H.S.H.K.K.S.HO',), bv=84),
                        dict(lead=('violon',94,58,0), double=('cor',84,-12), nappe=('cuivres',52), arp=('disto',42,'puissance'), basse=('basse',98,'11b11.1111b11.51'), contre=('timbales',80), batt=('K.HKS.H.KKH.S.HO',), bv=90)]),
 'boss': dict(passes=[dict(lead=('cuivres',84,62,0), nappe=('choeur',66), arp=('trem',70,'serre'), basse=('basse',96,'11.111.111.1115b'), contre=('timbales',88), batt=('K.KHS.HKK.KHS.HO',), bv=88),
                      dict(lead=('violon',94,58,0), double=('trompette',82,-12), nappe=('choeur',80), arp=('disto',50,'puissance'), basse=('basse',98,'11.111.111.1115b'), contre=('timbales',94), batt=('KHKHS.HKK.KHSTtO',), bv=94)]),
 'final': dict(passes=[dict(lead=('cor',94,60,0), nappe=('choeur',84), arp=('trem',72,'serre'), basse=('basse',94,'1.11b.1.1.11b.15'), contre=('timbales',92), batt=('K.HKS.H.KKH.S.OK',), bv=88),
                       dict(lead=('violon',98,58,0), double=('cuivres',82,-12), nappe=('choeur',92), arp=('orgue',46,'puissance'), basse=('basse',100,'1.11b.1.1.11b.15'), contre=('timbales',98), batt=('KHHKS.H.KKH.STtK',), bv=96)]),
 'victoire': dict(passes=[dict(lead=('trompette',104,60,0), double=('cor',88,-12), nappe=('cuivres',72), arp=None, basse=('contrebasse',90,'1...1...1.1.5.5.'), contre=('timbales',96), batt=('K...S.S.K.S.SSSS',), bv=80),
                          dict(lead=('trompette',84,60,0), double=('flute',58,0), nappe=('cordes',52), arp=('pizz',84,'valse'), basse=('contrebasse',92,'1..15..11..15.b.'), contre=('cor',46), batt=('K.HHS.HKK.HHS.H.',), bv=66)]),
 'fin': dict(passes=[dict(lead=('piano',92,60,0), nappe=('cordes2',58), arp=('harpe',56,'harpe'), basse=('contrebasse',66,'1.......5.......')),
                     dict(lead=('violon',94,58,0), double=('violoncelle',72,-12), nappe=('cordes',78), arp=('piano',62,'harpe'), basse=('contrebasse',78,'1.......5.......'), contre=('cor',60), batt=('................','C...............'), bv=50)]),
 'grotte': dict(passes=[dict(lead=('ocarina',80,64,0), nappe=('atmos',54), arp=('vibra',58,'cloches'), basse=('contrebasse',66,'1...............'), batt=('........W.......',), bv=40),
                        dict(lead=('hautbois',80,60,0), nappe=('cordes2',56), arp=('marimba',70,'cloches'), basse=('contrebasse',74,'1.......5.......'), contre=('violoncelle',56), batt=('u.....U.W.......',), bv=48)]),
 'souvenir': dict(passes=[dict(lead=('boite',96,64,0), nappe=('cordes2',36), arp=('harpe',48,'harpe'), basse=None),
                          dict(lead=('piano',88,60,0), double=('violon',62,0), nappe=('cordes2',60), arp=('harpe',54,'harpe'), basse=('contrebasse',60,'1.......5.......'))]),
 'tour': dict(passes=[dict(lead=('cloches',80,64,0), double=('voix',74,0), nappe=('choeur',58), arp=('harpe',74,'serre'), basse=('basse',80,'1...1...5...1...'), batt=('t.......t...t...',), bv=70),
                      dict(lead=('cor',94,60,0), double=('flute',70,12), nappe=('cordes',74), arp=('pizz',84,'serre'), basse=('basse',88,'1.1.1.5.1.1.b.5.'), contre=('timbales',76), batt=('K..KS...K.K.S..t',), bv=74)]),
}
def fabrique(nom, S):
    rnd = random.Random(nom); beats = S['beats']; ch = [accord(x) for x in S['accords'].split()]; L = len(ch) * beats; ev = {}
    def add(canal, t, d, n, v): n = int(n); v = max(1, min(127, int(v))); ev.setdefault(canal, []).append((max(0, t), 1, n, v)); ev[canal].append((t + max(.05, d), 0, n, 0))
    mel = []; t = 0; toks = S['melodie'].replace('- :', '-:').replace('|', ' ').split()
    for x in toks:
        n, d = x.split(':'); d = 1 / 3 if d == 't' else float(d)
        if n != '-': p, i = note(n); mel.append((t, d, p + 12 * (int(n[i:]) + 1)))
        t += d
    assert abs(t - L) < .01, nom
    prog = {}; vol = {}; pan = {}; bouts = []
    chans = {}
    def canal(role, k, inst, volume, pano):
        key = (role, inst)
        if key not in chans:
            c = len(chans); c += c >= 9; assert c < 16, nom; chans[key] = c; prog[c] = I[inst]; vol[c] = volume; pan[c] = pano
        return chans[key]
    # quatre passages : A, B, A, B. On garde les deux derniers : les queues de réverbération du début y sont déjà.
    # avec une introduction : intro, boucle, boucle ; on garde tout, et le jeu reprend au début de la dernière boucle.
    ni = S.get('intro', 0); tout = (ch, mel); secs = [(rep * L, rep % 2, 0, len(ch)) for rep in range(4)] if not ni else [(0, 0, 0, ni), (ni * beats, 1, ni, len(ch)), (len(ch) * beats, 1, ni, len(ch))]
    for T0, k, b0, b1 in secs:
        ch = tout[0][b0:b1]; mel = [(a - b0 * beats, d, n) for a, d, n in tout[1] if b0 * beats <= a + 1e-6 < b1 * beats]; Q = P[nom]['passes'][k]; h = lambda a=.012: rnd.uniform(-a, a)
        ins, lv, pa, octv = Q['lead']; c = canal('lead', k, ins, lv, pa)
        for (a, d, n) in mel: add(c, T0 + a + h(), d * .96, n + octv, 84 + 14 * (a % beats == 0) + 6 * (d >= 1.5) + rnd.uniform(-5, 5))
        if Q.get('double'):
            ins, lv, o = Q['double']; c = canal('double', k, ins, lv, 78)
            for (a, d, n) in mel: add(c, T0 + a + h(), d * .95, n + o, 78 + rnd.uniform(-5, 5))
        for b, (r, q, ba) in enumerate(ch):
            t = T0 + b * beats; nx = ch[(b + 1) % len(ch)]
            if Q.get('nappe'):
                ins, lv = Q['nappe']; c = canal('nappe', k, ins, lv, 50); notes = sorted({48 + (r + x) % 12 + 12 for x in q} | {48 + r % 12 if r < 7 else 36 + r})
                for n in notes: add(c, t + h(), beats * .99, n, 66 + rnd.uniform(-4, 4))
            if Q.get('basse'):
                ins, lv, pat = Q['basse']; c = canal('basse', k, ins, lv, 64); st = beats * 4; root = 36 + ba if ba < 8 else 24 + ba
                for i in range(st):
                    p = pat[i % len(pat)]
                    if p == '.': continue
                    n = {'1': root, 'b': root + 12, '5': 36 + (r + q[min(2, len(q) - 1)]) % 12, '3': 36 + (r + q[1]) % 12}[p]; m = 1
                    while i + m < st and pat[(i + m) % len(pat)] == '.': m += 1
                    add(c, t + i / 4 + h(.006), m / 4 * .92, n, 92 - 12 * (i % 4 != 0) + rnd.uniform(-4, 4))
            if Q.get('arp'):
                ins, lv, st = Q['arp']; c = canal('arp', k, ins, lv, 84); tone = lambda i, base: base + r + q[i % len(q)] + 12 * (i // len(q))
                if st == 'harpe':
                    for i in range(beats * 2): add(c, t + i / 2 + h(), 1.2, tone((0,2,3,4,5,4,3,2)[i % 8], 48), 70 + 12 * (i == 0) + rnd.uniform(-6, 6))
                    if b % 8 == 7:
                        for i in range(7): add(c, t + beats - 1 + i / 8, .8, tone(i, 60), 52 + i * 3)
                elif st == 'valse':
                    for i in range(beats):
                        if i == 0 and beats == 3: continue
                        if beats == 4 and i % 2 == 0: continue
                        for j in (1, 2, 3): add(c, t + i + h(.01) + j * .012, .55, tone(j, 48), 64 + rnd.uniform(-6, 6))
                elif st == 'cloches':
                    for i in range(beats * 2): add(c, t + i / 2 + h(), 1, tone((0,1,2,4,3,2,5,4)[(i + b * 3) % 8], 60), 58 + 10 * (i % 4 == 0) + rnd.uniform(-6, 6))
                elif st == 'koto':
                    for i in range(beats * 2): add(c, t + i / 2 + h(), .9, tone((0,2,3,5,3,2)[i % 6], 48), 74 + 10 * (i % 4 == 0) + rnd.uniform(-8, 8))
                    if b % 4 == 3:
                        for i in range(9): add(c, t + beats - 1 + i * .09, .5, 57 + 12 + (0,3,5,7,10)[i % 5] + 12 * (i // 5), 56 + 4 * i)
                elif st == 'picking':
                    for i in range(beats * 2): add(c, t + i / 2 + h(), .8, tone((0,2,3,4,1,3,4,2)[i % 8], 40 if r < 10 else 28), 76 + 10 * (i % 4 == 0) + rnd.uniform(-7, 7))
                    if b % 4 == 0:
                        for i in range(4): add(c, t + i * .03, 2.5, tone(i, 52), 62)
                elif st == 'serre':
                    for i in range(beats * 2): add(c, t + i / 2 + h(.008), .42, tone((i * 3 + b) % 6, 52), 72 + 14 * (i % 4 == 0) + rnd.uniform(-6, 6))
                elif st == 'puissance':
                    for i, d in ((0, 1.4), (1.5, .45), (2, 1.4), (3.5, .45)):
                        for x in (0, 7, 12): add(c, t + i + h(.006), d, 40 + (r + 8) % 12 + x, 80)
            if Q.get('contre'):
                ins, lv = Q['contre']; c = canal('contre', k, ins, lv, 40)
                if ins == 'timbales':
                    add(c, t, .9, 36 + ba if ba < 10 else 24 + ba, 96)
                    if b % 4 == 3: [add(c, t + beats - 1 + i / 4, .24, 36 + nx[2] if nx[2] < 10 else 24 + nx[2], 70 + 8 * i) for i in range(4)]
                elif ins in ('pizz', 'dulcimer'):
                    for i in range(beats): add(c, t + i + .5 + h(), .4, 60 + (r + q[(i + 1) % len(q)]) % 12, 70)
                else: # contrechant : la tierce puis la note commune la plus proche
                    a = 48 + (r + q[1]) % 12; z = min((48 + (nx[0] + x) % 12 for x in nx[1]), key=lambda n: abs(n - a)); add(c, t, beats * .52, a + 12, 74); add(c, t + beats * .5, beats * .5, (a + z) // 2 + 12 if ((a + z) // 2 - r) % 12 in [x % 12 for x in q] else 60 + (r + q[2 % len(q)]) % 12, 70)
            if Q.get('batt'):
                for g, pat in enumerate(Q['batt']):
                    if g == 1 and b % 8: continue
                    for i in range(beats * 4):
                        p = pat[i % len(pat)]
                        if p != '.': add(9, t + i / 4 + h(.005), .2, D[p], Q['bv'] * (1.12 if i % 4 == 0 else .92) + rnd.uniform(-5, 5))
                if S['bpm'] > 120 and beats == 4:
                    if b % 8 == 0: add(9, t, 1, D['C'], Q['bv'] + 6)
                    if b % 8 == 7: [add(9, t + 3 + i / 4, .2, D['S' if i < 2 else 'T'], Q['bv'] - 12 + 8 * i) for i in range(4)]
    mf = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(S['bpm']))); msgs = []
    for c in ev:
        if c != 9: msgs.append((0, 0, mido.Message('program_change', channel=c, program=prog[c]))); msgs += [(0, 0, mido.Message('control_change', channel=c, control=7, value=vol[c])), (0, 0, mido.Message('control_change', channel=c, control=10, value=pan[c]))]
        msgs.append((0, 0, mido.Message('control_change', channel=c, control=91, value=25 if c == 9 else 62)))
        for (t, on, n, v) in ev[c]: msgs.append((round(t * TPB), 1 + on, mido.Message('note_on' if on else 'note_off', channel=c, note=n, velocity=v)))
    msgs.sort(key=lambda m: (m[0], m[1])); last = 0
    for t, _, m in msgs: tr.append(m.copy(time=t - last)); last = t
    beat = 60 / S['bpm']; dur = 2 * L * beat; deb = dur
    if ni: deb = 0; dur = (len(tout[0]) + len(tout[0]) - ni) * beats * beat
    with tempfile.TemporaryDirectory() as d:
        mf.save(d + '/a.mid'); subprocess.run(['fluidsynth', '-ni', '-r', '48000', '-g', '0.55', '-o', 'synth.reverb.room-size=0.62', '-o', 'synth.reverb.level=0.75', '-o', 'synth.reverb.damp=0.35', '-o', 'synth.reverb.width=1', '-o', 'synth.polyphony=512', '-F', d + '/a.wav', '-O', 's24', SF, d + '/a.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        lo = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-ss', str(deb), '-t', str(dur), '-i', d + '/a.wav', '-af', 'volumedetect,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I_ = float(lo.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0]); g = -17.5 - I_
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(deb), '-t', str(dur), '-i', d + '/a.wav', '-af', f'volume={g:.2f}dB,alimiter=limit=0.92:level=0:attack=4:release=60,equalizer=f=250:t=q:w=1:g=-1.2,equalizer=f=9000:t=h:w=4000:g=1.5', '-ar', '44100', '-c:a', 'libvorbis', '-q:a', '4', '-metadata', 'title=' + nom, '-metadata', 'artist=Effy\'s Adventure', os.path.join(R, 'data/musique', nom + '.ogg')], check=True)
    if ni: open(os.path.join(R, 'data/musique/boucles.txt'), 'w').write(f'# morceau : seconde où reprendre la boucle\n{nom} {len(tout[0]) * beats * beat:.4f}\n')
    print(f'{nom:10s} {dur:6.1f} s  {I_:.1f} LUFS  {os.path.getsize(os.path.join(R, "data/musique", nom + ".ogg")) / 1e6:.2f} Mo', flush=True)
if __name__ == '__main__':
    S = json.load(open(os.path.join(R, 'tools/fabrique/partitions.json'), encoding='utf8')); os.makedirs(os.path.join(R, 'data/musique'), exist_ok=True)
    for n in (sys.argv[1:] or S): fabrique(n, S[n])
