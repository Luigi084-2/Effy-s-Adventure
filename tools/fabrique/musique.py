#!/usr/bin/env python3
"""Fabrique data/musique/*.ogg : partitions (partitions.json) -> orchestration -> fluidsynth (banque FluidR3, MIT) -> mixage -> Ogg Vorbis.

La mélodie et les accords viennent de partitions.json ; l'orchestration de chaque morceau est décrite dans ORCH, plus bas.
Un morceau est joué en plusieurs passages, du plus intime au plus ample. Chaque pupitre est rendu seul, équilibré à un niveau précis,
adouci dans l'aigu, placé dans l'orchestre, puis l'ensemble sonne dans la même salle. La fin est coupée pour boucler sans raccord audible.
Usage : musique.py [morceaux…]   Il faut fluidsynth, ffmpeg, et les modules mido, numpy et scipy."""
import itertools, json, os, random, subprocess, sys, tempfile, warnings
import mido, numpy as np
from scipy import signal
from scipy.io import wavfile
warnings.filterwarnings('ignore', category=wavfile.WavFileWarning)
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); SF = os.environ.get('EFFY_SF2', '/usr/share/sounds/sf2/FluidR3_GM.sf2'); TPB = 480; SR = 44100
QUAL = {'': (0,4,7), 'm': (0,3,7), '7': (0,4,7,10), 'm7': (0,3,7,10), 'M7': (0,4,7,11), 'sus4': (0,5,7), 'sus2': (0,2,7), '5': (0,7,12), 'dim': (0,3,6), 'add9': (0,4,7,14), '6': (0,4,7,9), 'm6': (0,3,7,9)}
def note(s, i=0):
    n = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[s[i]]; i += 1
    if i < len(s) and s[i] in '#b': n += 1 if s[i] == '#' else -1; i += 1
    return n, i
def accord(s, tr=0):
    a, _, b = s.partition('/'); r, i = note(a); return (r + tr) % 12, QUAL[a[i:]], ((note(b)[0] if b else r) + tr) % 12
# pupitres : programme General MIDI, famille, place (-1 gauche, 1 droite), note la plus grave et la plus aiguë, registre préféré
I = {
 'violons1': (48,'cordes',-.55,55,88,74), 'violons2': (49,'cordes',-.25,55,81,69), 'altos': (48,'cordes',.30,48,74,62), 'celli': (48,'cordes',.55,36,67,52), 'basses': (49,'cordes',.70,24,50,36), 'contrebasse': (43,'cordes',.60,24,50,36),
 'violon': (40,'solo',-.25,55,86,72), 'violoncelle': (42,'solo',.35,36,69,55), 'trem': (44,'cordes',-.10,48,84,64), 'pizz': (45,'pizz',.10,36,79,60),
 'flute': (73,'bois',-.12,60,89,78), 'hautbois': (68,'bois',.12,58,82,72), 'cor_anglais': (69,'bois',.18,52,76,64), 'clarinette': (71,'bois',-.20,50,82,68), 'basson': (70,'bois',.22,34,64,48),
 'cors': (60,'cuivre',-.40,41,74,60), 'trompettes': (56,'cuivre',.35,53,79,69), 'trombones': (57,'cuivre',.55,40,67,53), 'tuba': (58,'cuivre',.62,24,53,36), 'cuivres': (61,'cuivre',.10,43,77,62),
 'choeur': (52,'voix',0,43,81,64), 'voix': (53,'voix',0,50,84,70), 'harpe': (46,'pince',-.65,28,98,62), 'celesta': (8,'clair',-.45,60,100,80), 'glock': (9,'clair',.40,72,100,86), 'boite': (10,'clair',-.1,60,96,78), 'vibra': (11,'clair',.35,53,89,70), 'marimba': (12,'pince',.40,45,86,64), 'cloches': (14,'clair',.45,55,84,67),
 'piano': (0,'pince',-.10,28,96,66), 'nylon': (24,'pince',.30,40,84,60), 'acier': (25,'pince',.30,40,84,60), 'accordeon': (21,'bois',.30,53,84,64), 'harmonica': (22,'bois',-.05,55,84,72), 'sifflet': (78,'bois',-.05,60,86,76),
 'shaku': (77,'bois',-.10,55,84,72), 'erhu': (110,'solo',.10,55,84,72), 'koto': (107,'pince',.38,43,86,64), 'dulcimer': (15,'pince',-.40,48,86,68), 'ocarina': (79,'bois',0,57,86,74), 'halo': (94,'voix',0,43,80,62), 'chaud': (89,'voix',0,40,80,60),
 'timbales': (47,'perc',.15,36,53,43), 'taiko': (116,'perc',-.1,36,55,43), 'percu': (48,'perc',0,0,127,0), 'inverse': (119,'perc',-.2,0,127,60)}
# percussions d'orchestre (jeu 48 de la batterie General MIDI)
D = dict(K=36, S=38, C=57, c=59, L=39, A=70, W=76, w=77, U=62, u=63, G=81, M=54)
# correction par famille : (étagère aiguë en Hz, dB), (creux de présence en Hz, dB), coupe-haut, envoi dans la salle
TIMBRE = {'cordes': ((4500,-2.0),(2600,-1.0),14000,.28), 'solo': ((4000,-4),(2700,-2.5),11000,.30), 'bois': ((5500,-1.5),(2900,-1),14000,.32), 'cuivre': ((3400,-3),(2100,-2),11000,.36), 'voix': ((4500,-2),(2500,-1),12000,.44),
 'pizz': ((5500,-1),(2500,0),14000,.30), 'pince': ((6000,-1.5),(3000,-1),15000,.26), 'clair': ((6500,-3),(3500,-1.5),14000,.34), 'perc': ((5000,-2),(3000,-1),14000,.30)}
def p(dyn, *voix): return dict(dyn=dyn, voix=voix)
# une voix : (pupitre, rôle, niveau en dB sous la mélodie, première mesure, dernière mesure)
# rôles : mel (:-12, :+12, :sous = deuxième voix à la tierce ou la sixte), tapis:voix (0 grave … 3 aigu), puls:rythme:voix, arp:genre, basse:rythme, contre, traits, gliss, roulement, vague, perc:rythme
TRANSITIONS = (('harpe','gliss',-13), ('timbales','roulement',-13), ('inverse','vague',-19))
ORCH = {
 'titre': (0, [p((-8,-5), ('flute','mel',0), ('harpe','arp:harpe',-7), ('violons2','tapis:23',-10,4), ('altos','tapis:1',-10,4), ('celli','tapis:0',-9,8), ('hautbois','contre',-8,16), ('celesta','arp:goutte',-15,16), ('basses','basse:1.......1.......',-9,8), ('harpe','gliss',-12)),
   p((-4,-2), ('violons1','mel',0), ('cors','contre',-6), ('violons2','tapis:23',-9), ('altos','arp:vague',-9), ('celli','tapis:01',-8), ('harpe','arp:harpe',-10), ('basses','basse:1...5...1...5...',-7), ('clarinette','mel:sous',-8,16), ('flute','traits',-12), *TRANSITIONS),
   p((-1,0), ('violons1','mel',0), ('cors','mel:-12',-3), ('violons2','mel:sous',-6), ('flute','mel',-9,16), ('trompettes','tapis:2',-13,16), ('trombones','tapis:01',-10), ('altos','arp:vague',-8), ('celli','contre',-5), ('choeur','tapis:123',-10,8), ('basses','basse:1...5...1...5...',-5), ('tuba','basse:1.......5.......',-10), ('harpe','arp:harpe',-11), ('timbales','basse:1.......5.......',-9), ('percu','perc:C...............',-15), ('flute','traits',-11), *TRANSITIONS)]),
 'terre': (0, [p((-7,-5), ('clarinette','mel',0), ('nylon','arp:valse',-7), ('pizz','basse:1...3...3...',-7), ('violons2','tapis:23',-12,8), ('altos','tapis:1',-12,8), ('basson','contre',-8,16)),
   p((-4,-3), ('flute','mel',0), ('hautbois','mel:sous',-7,8), ('accordeon','arp:valse',-10), ('altos','puls:....x...x...:12',-9), ('celli','contre',-6), ('violons2','tapis:3',-11), ('pizz','basse:1...3...3...',-6), ('basses','basse:1...........',-9), ('percu','perc:....A...A...',-19), ('clarinette','traits',-12), *TRANSITIONS),
   p((-2,0), ('violons1','mel',0), ('cors','mel:-12',-6), ('violons2','mel:sous',-7), ('altos','puls:....x...x...:12',-8), ('celli','contre',-5), ('harpe','arp:harpe',-11), ('trombones','tapis:01',-14,16), ('pizz','basse:1...3...3...',-7), ('basses','basse:1...........',-6), ('timbales','basse:1...........',-11), ('glock','mel:+12',-20,16), ('percu','perc:K...A...A...',-16), ('flute','traits',-11), *TRANSITIONS),
   p((-3,-6), ('violoncelle','mel:-12',0,0,16), ('hautbois','mel',-1,16), ('nylon','arp:valse',-8), ('harpe','arp:harpe',-10), ('violons2','tapis:23',-10), ('altos','tapis:1',-10), ('pizz','basse:1...3...3...',-7), ('clarinette','contre',-9))]),
 'mars': (-2, [p((-8,-6), ('voix','mel',0), ('halo','tapis:123',-9), ('vibra','arp:goutte',-9), ('basses','basse:1...............',-8), ('celesta','arp:goutte',-15,16), ('altos','tapis:12',-12,16)),
   p((-5,-2), ('cor_anglais','mel',0), ('violons2','tapis:23',-9), ('altos','tapis:1',-9), ('celli','puls:x..x..x.x..x..x.:0',-10), ('harpe','arp:harpe',-9), ('halo','tapis:123',-13), ('cors','contre',-8,8), ('flute','mel:sous',-9,16), ('basses','basse:1.......5.......',-7), ('taiko','basse:1.......1..1....',-15), *TRANSITIONS),
   p((-1,0), ('violons1','mel',0), ('cors','mel:-12',-4), ('voix','mel',-7), ('choeur','tapis:123',-9), ('violons2','arp:vague',-9), ('altos','puls:x..x..x.x..x..x.:12',-10), ('celli','contre',-5), ('trombones','tapis:01',-11), ('basses','basse:1.....1.5.....5.',-6), ('tuba','basse:1...............',-10), ('celesta','arp:goutte',-16), ('timbales','basse:1.......1.....5.',-9), ('taiko','basse:1..1..1.1..1..1.',-14), *TRANSITIONS)]),
 'chine': (0, [p((-8,-6), ('shaku','mel',0), ('koto','arp:koto',-7), ('violons2','tapis:23',-13,8), ('altos','tapis:1',-13,8), ('contrebasse','basse:1...............',-9), ('percu','perc:........W.......',-19)),
   p((-4,-2), ('erhu','mel',0), ('koto','arp:koto',-8), ('flute','contre',-9,8), ('violons2','tapis:23',-9), ('altos','tapis:1',-9), ('celli','tapis:0',-8), ('dulcimer','arp:goutte',-14), ('pizz','basse:1.......5.......',-8), ('basses','basse:1...............',-9), ('taiko','basse:1...............',-14), *TRANSITIONS),
   p((-1,0), ('violons1','mel',0), ('erhu','mel',-7), ('cors','mel:-12',-5), ('flute','mel',-9,16), ('violons2','mel:sous',-8), ('altos','arp:vague',-9), ('celli','contre',-5), ('harpe','arp:harpe',-11), ('koto','arp:koto',-11), ('trombones','tapis:01',-12), ('basses','basse:1.......5.......',-6), ('taiko','basse:1.....1.1.......',-10), ('percu','perc:C...............',-17), *TRANSITIONS)]),
 'nevada': (0, [p((-7,-5), ('harmonica','mel',0), ('acier','arp:picking',-6), ('contrebasse','basse:1.......5.......',-8), ('violons2','tapis:23',-13,8), ('altos','tapis:1',-13,8)),
   p((-4,-2), ('sifflet','mel',-1), ('cor_anglais','mel:-12',-7), ('nylon','arp:picking',-8), ('violons2','tapis:23',-9), ('altos','tapis:1',-9), ('celli','contre',-6), ('basses','basse:1...5...1...5...',-7), ('percu','perc:....A.......A...',-18), ('cors','tapis:12',-13,16), *TRANSITIONS),
   p((-1,0), ('violons1','mel',0), ('cors','mel:-12',-3), ('trompettes','mel:-12',-9,16), ('violons2','mel:sous',-8), ('acier','arp:picking',-11), ('altos','puls:x.xxx.xxx.xxx.xx:12',-9), ('celli','contre',-5), ('voix','tapis:23',-10,8), ('trombones','tapis:01',-11), ('basses','basse:1...5...1...5...',-6), ('timbales','basse:1.......5.......',-9), ('taiko','basse:1..11.1.1..11.1.',-14), ('percu','perc:C...............',-18), *TRANSITIONS)]),
 'combat': (-4, [p((-4,-2.5), ('cors','mel:-12',0), ('altos','mel',-7), ('celli','puls:x.xxx.xxx.xxx.xx:0',-5), ('violons2','puls:x...x...x...x...:23',-9), ('trem','tapis:12',-12), ('basses','basse:1.....1.1...1.5.',-5), ('timbales','basse:1.......1.....5.',-8), ('taiko','basse:1..1..1.1..1..1.',-11), ('percu','perc:....S.......S..S',-17,8), ('basson','basse:1...1...1...1...',-10)),
   p((-2.5,-1), ('violons1','mel',0), ('clarinette','mel:-12',-7), ('violons2','puls:x.xxx.xxx.xxx.xx:23',-9), ('altos','puls:x.xxx.xxx.xxx.xx:12',-8), ('celli','contre',-5), ('cors','contre',-7,8), ('trombones','puls:x.......x.....x.:01',-10), ('basses','basse:1.1.1.1.1.1.1.5.',-5), ('timbales','basse:1.......1.....5.',-7), ('taiko','basse:1..1..1.1..1..1.',-10), ('percu','perc:K...S...K.K.S...',-14), ('flute','traits',-11), *TRANSITIONS),
   p((-1,0), ('violons1','mel',0), ('cors','mel:-12',-2), ('trompettes','mel:-12',-7), ('violons2','mel:sous',-7), ('altos','puls:x.xxx.xxx.xxx.xx:12',-7), ('celli','puls:x.xxx.xxx.xxx.xx:0',-6), ('choeur','tapis:123',-10,8), ('trombones','tapis:01',-8), ('tuba','basse:1.......1...5...',-8), ('basses','basse:1.1.1.1.1.1.1.5.',-5), ('timbales','basse:1...1...1.1.1.5.',-7), ('taiko','basse:1..1..1.1..1..1.',-9), ('percu','perc:K...S...K.K.S..S',-13), ('flute','traits',-11), *TRANSITIONS)]),
 'boss': (-3, [p((-4,-2.5), ('trombones','mel:-24',-1), ('cors','mel:-12',0), ('trem','tapis:123',-9), ('celli','puls:x.xxx.x.x.xxx.x.:0',-6), ('basses','basse:1...1...1...1.5.',-5), ('choeur','tapis:01',-10,8), ('timbales','basse:1.....1.1.....5.',-7), ('taiko','basse:1..1....1..1.1..',-10), ('basson','basse:1...1...1...1...',-9)),
   p((-2.5,-1), ('violons1','mel',0), ('cors','mel:-12',-4), ('altos','puls:x.xxx.x.x.xxx.x.:12',-8), ('violons2','puls:x...x...x...x...:23',-9), ('celli','contre',-5), ('choeur','tapis:123',-8), ('trombones','puls:x.....x.x.......:01',-9), ('basses','basse:1.111.1.1.111.5.',-5), ('tuba','basse:1.......1.......',-9), ('timbales','basse:1.....1.1.....5.',-7), ('taiko','basse:1..1..1.1..1.1.1',-9), ('percu','perc:K.......K...S...',-14), ('clarinette','traits',-12), *TRANSITIONS),
   p((-1,0), ('violons1','mel',-1), ('choeur','mel:-12',-5), ('cors','mel:-12',-2), ('trompettes','mel:sous',-10), ('violons2','puls:x.xxx.x.x.xxx.x.:23',-9), ('altos','puls:x.xxx.x.x.xxx.x.:12',-8), ('celli','contre',-6), ('trombones','tapis:01',-7), ('tuba','basse:1.......1...5...',-8), ('basses','basse:1.111.1.1.111.5.',-5), ('timbales','basse:1...1.1.1...1.5.',-6), ('taiko','basse:1..1..1.1..1.1.1',-8), ('percu','perc:K...S...K.K.S...',-13), ('cloches','basse:1...............',-15), *TRANSITIONS)]),
 'final': (-5, [p((-5,-3), ('celli','mel:-24',-1), ('choeur','tapis:123',-7), ('cors','mel:-12',-3,8), ('trem','tapis:12',-10), ('altos','puls:x...x...x...x...:12',-9), ('basses','basse:1.......1.....5.',-6), ('harpe','arp:harpe',-12), ('timbales','basse:1.......1.....5.',-8), ('taiko','basse:1.......1..1....',-11)),
   p((-3,-1), ('violons1','mel',0), ('cors','mel:-12',-4), ('violons2','arp:vague',-9), ('altos','puls:x.xxx.xxx.xxx.xx:12',-8), ('celli','contre',-5), ('choeur','tapis:123',-10), ('trombones','tapis:01',-10), ('basses','basse:1.1.1.1.1.1.1.5.',-5), ('timbales','basse:1.....1.1.....5.',-7), ('taiko','basse:1..1..1.1..1..1.',-9), ('percu','perc:K...S...K.K.S...',-14), ('flute','traits',-11), *TRANSITIONS),
   p((-.5,0), ('violons1','mel',0), ('cors','mel:-12',-2), ('choeur','mel:-12',-5), ('trompettes','mel:-12',-7), ('violons2','mel:sous',-7), ('altos','puls:x.xxx.xxx.xxx.xx:12',-8), ('celli','contre',-5), ('trombones','tapis:01',-7), ('tuba','basse:1.......5.......',-8), ('voix','tapis:23',-11), ('basses','basse:1.1.1.1.1.1.1.5.',-5), ('cloches','basse:1...............',-15), ('timbales','basse:1...1...1.1.1.5.',-6), ('taiko','basse:1..1..1.1..1..1.',-8), ('percu','perc:C...S...K.K.S..S',-13), ('flute','traits',-11), *TRANSITIONS)]),
 'victoire': (-2, [p((0,0), ('trompettes','mel:-12',0), ('cors','mel:sous',-3), ('violons1','mel',-4), ('trombones','tapis:01',-6), ('tuba','basse:1.......1.......',-7), ('cuivres','tapis:123',-9), ('basses','basse:1...1...1.1.5.5.',-6), ('timbales','basse:1...1...1.1.5.5.',-6), ('percu','perc:C...S.S.K.S.SSSS',-13), ('harpe','gliss',-9)),
   p((-4,-3), ('flute','mel',0), ('clarinette','mel:sous',-6), ('pizz','puls:..x...x...x...x.:123',-8), ('cors','contre',-9), ('violons2','tapis:23',-11), ('celli','tapis:0',-10), ('basses','basse:1...5...1...5...',-7), ('percu','perc:....A.......A...',-19), ('harpe','arp:harpe',-12)),
   p((-2,-2), ('violons1','mel',0), ('cors','mel:-12',-5), ('violons2','mel:sous',-7), ('altos','puls:..x...x...x...x.:12',-9), ('celli','contre',-6), ('trombones','tapis:01',-12), ('basses','basse:1...5...1...5...',-6), ('timbales','basse:1.......5.......',-11), ('glock','mel:+12',-21), ('percu','perc:K...A...K...A...',-17), *TRANSITIONS)]),
 'victoire2': (0, [p((0,0), ('trompettes','mel:-12',0), ('cors','mel:sous',-3), ('violons1','mel',-4), ('trombones','tapis:01',-7), ('cuivres','tapis:123',-9), ('tuba','basse:1...........',-7), ('basses','basse:1...5...5...',-7), ('timbales','basse:1...5.5.5.5.',-7), ('percu','perc:C...S.S.S.SS',-14), ('harpe','gliss',-9)),
   p((-3,-2), ('violons1','mel',0), ('flute','mel',-7), ('clarinette','mel:sous',-6), ('accordeon','arp:valse',-9), ('violons2','puls:....x...x...:23',-9), ('altos','puls:....x...x...:12',-9), ('pizz','basse:1...........',-5), ('basses','basse:1...........',-7), ('celli','contre',-8), ('percu','perc:K...L...L...',-15), ('glock','mel:+12',-20)),
   p((-1,-1), ('trompettes','mel:-12',0), ('violons1','mel',-2), ('flute','mel',-8), ('cors','mel:sous',-6), ('violons2','puls:....x...x...:23',-8), ('altos','puls:....x.x.x.x.:12',-9), ('trombones','puls:....x...x...:01',-11), ('celli','contre',-6), ('tuba','basse:1...........',-8), ('basses','basse:1...5...5...',-6), ('timbales','basse:1.......5...',-10), ('percu','perc:C...S...S...',-15), ('glock','mel:+12',-20), *TRANSITIONS)]),
 'fin': (0, [p((-8,-6), ('piano','mel',0), ('violons2','tapis:23',-12,4), ('altos','tapis:1',-12,4), ('celli','tapis:0',-11,8), ('harpe','arp:harpe',-11,8), ('clarinette','contre',-10,16)),
   p((-4,-2), ('violoncelle','mel:-12',0,0,8), ('violons1','mel',0,8), ('piano','arp:harpe',-11), ('violons2','tapis:23',-9), ('altos','tapis:1',-9), ('cors','contre',-7), ('celli','tapis:0',-8,8), ('basses','basse:1.......5.......',-7), ('hautbois','mel:sous',-9,8), *TRANSITIONS),
   p((-1,0), ('violons1','mel',0), ('cors','mel:-12',-4), ('violons2','mel:sous',-6), ('voix','mel',-9), ('altos','arp:vague',-9), ('celli','contre',-5), ('choeur','tapis:123',-10), ('trombones','tapis:01',-10), ('harpe','arp:harpe',-10), ('basses','basse:1.......5.......',-6), ('tuba','basse:1...............',-11), ('timbales','basse:1.......5.......',-10), ('percu','perc:C...............',-17), *TRANSITIONS)]),
 'grotte': (0, [p((-6,-5), ('cor_anglais','mel',0), ('trem','tapis:12',-14), ('vibra','arp:goutte',-11), ('celli','tapis:0',-9), ('basses','basse:1...............',-8), ('percu','perc:........W.......',-22)),
   p((-3,-1), ('violoncelle','mel:-12',0), ('flute','mel',-8,8), ('violons2','tapis:23',-10), ('altos','tapis:1',-10), ('harpe','arp:harpe',-12), ('celesta','arp:goutte',-17), ('basson','contre',-8), ('basses','basse:1.......5.......',-7), ('taiko','basse:1...............',-14), ('voix','tapis:23',-15,8), ('timbales','roulement',-15)),
   p((-2,-4), ('clarinette','mel',0), ('violons2','tapis:23',-10), ('altos','arp:vague',-11), ('cors','contre',-8), ('celli','tapis:0',-9), ('basses','basse:1.......5.......',-7), ('marimba','arp:goutte',-13), ('inverse','vague',-20))]),
 'souvenir': (0, [p((-6,-5), ('boite','mel',0), ('harpe','arp:harpe',-9), ('violons2','tapis:23',-14,4), ('altos','tapis:1',-14,4)),
   p((-3,-2), ('piano','mel',0), ('violoncelle','contre',-6), ('violons2','tapis:23',-10), ('altos','tapis:1',-10), ('celli','tapis:0',-10), ('harpe','arp:harpe',-11), ('basses','basse:1.......5.......',-9), ('flute','mel',-9,8)),
   p((-1,-3), ('violons1','mel',0), ('cors','contre',-8), ('clarinette','mel:-12',-8), ('violons2','mel:sous',-8), ('altos','arp:vague',-10), ('celli','tapis:01',-8), ('harpe','arp:harpe',-10), ('basses','basse:1.......5.......',-7), ('celesta','mel:+12',-20,8), ('harpe','gliss',-13))]),
 'tour': (-3, [p((-6,-4), ('cloches','mel:-12',-3), ('voix','mel',0), ('pizz','arp:ostinato',-8), ('choeur','tapis:12',-10), ('celli','tapis:0',-9), ('basses','basse:1.......5.......',-7), ('taiko','basse:1.......1...1...',-13)),
   p((-3,-2), ('cors','mel:-12',0), ('flute','mel',-6,8), ('violons2','arp:ostinato',-9), ('altos','arp:ostinato',-10), ('celli','contre',-6), ('violons1','tapis:3',-11), ('choeur','tapis:12',-12), ('basses','basse:1...1...5...1...',-6), ('timbales','basse:1.......5.......',-8), ('taiko','basse:1..1..1.1..1..1.',-11), ('percu','perc:....S.......S...',-18), *TRANSITIONS),
   p((-1,0), ('violons1','mel',0), ('cors','mel:-12',-3), ('trompettes','mel:-12',-9,16), ('violons2','arp:ostinato',-9), ('altos','puls:x.x.x.x.x.x.x.x.:12',-9), ('celli','contre',-5), ('choeur','tapis:123',-8), ('trombones','tapis:01',-9), ('tuba','basse:1...............',-9), ('basses','basse:1.1.1.5.1.1.1.5.',-5), ('cloches','basse:1...............',-14), ('timbales','basse:1...1...5...1...',-7), ('taiko','basse:1..1..1.1..1..1.',-10), ('percu','perc:K...S...K...S...',-15), ('flute','traits',-11), *TRANSITIONS)]),
}
# ---------------------------------------------------------------- écriture
def voix4(ch): # quatre voix qui bougent le moins possible d'un accord à l'autre
    plage = ((48,60),(53,67),(57,74),(62,79)); out = []; prev = (52,59,64,70)
    for r, q, ba in ch:
        pcs = {(r + x) % 12 for x in q}; best = None
        for v in itertools.product(*[[n for n in range(a, b + 1) if n % 12 in pcs] for a, b in plage]):
            if any(v[i] >= v[i + 1] for i in range(3)): continue
            c = sum(abs(a - b) for a, b in zip(v, prev)) + 9 * len(pcs - {n % 12 for n in v}) + sum(max(0, v[i + 1] - v[i] - 9) * 2 for i in range(3)) + .25 * sum(abs(a - b) for a, b in zip(v, (52,59,65,71)))
            if best is None or c < best[0]: best = (c, v)
        prev = best[1]; out.append(prev)
    return out
def gamme(ch, mel): # les sept notes les plus présentes : la gamme du morceau
    w = np.zeros(12)
    for r, q, _ in ch:
        for x in q: w[(r + x) % 12] += 2
    for _, d, n in mel: w[n % 12] += d
    return set(np.argsort(-w)[:7].tolist())
def ecrire(role, ins, ch, mel, V, G, beats, rnd, mes0, mes1):
    prog, fam, _, lo, hi, tess = I[ins]; ev = []; h = lambda a=.010: rnd.gauss(0, a); nom, *arg = role.split(':'); B = len(ch); L = B * beats
    def add(t, d, n, v): ev.append((t, d, int(n), v))
    def range_(n):
        while n > hi: n -= 12
        while n < lo: n += 12
        return n
    if nom == 'mel':
        sous = 'sous' in arg; o = sum(int(x) for x in arg if x != 'sous')
        for f0 in range(0, L, 8 * beats): # une même octave pour toute la phrase
            ph = [(t, d, n + o) for t, d, n in mel if f0 <= t < f0 + 8 * beats]
            if not ph: continue
            s = 0
            while max(n for *_, n in ph) + s > hi: s -= 12
            while min(n for *_, n in ph) + s < lo and max(n for *_, n in ph) + s + 12 <= hi: s += 12
            for t, d, n in ph:
                m = n + s
                if sous:
                    r, q, _ = ch[min(B - 1, int(t // beats))]; pcs = {(r + x) % 12 for x in q}; m = next((k for k in range(m - 3, m - 10, -1) if k % 12 in pcs), m - 12); m = m if m >= lo else m + 12
                lie = fam in ('cordes', 'solo', 'bois', 'cuivre', 'voix'); add(t + h(), d * (1.03 if lie and d >= 1 else .93), m, 84 + 9 * (t % beats == 0) + 5 * (d >= 1.5) + rnd.uniform(-4, 4))
    elif nom == 'tapis':
        for i in map(int, arg[0]):
            b = 0
            while b < B: # une note commune à deux accords est tenue
                e = b + 1
                while e < B and V[e][i] == V[b][i] and e % 8: e += 1
                add(b * beats + h(), (e - b) * beats * 1.015, range_(V[b][i]), 70 + rnd.uniform(-3, 3)); b = e
    elif nom == 'puls':
        pat = arg[0]
        for b in range(B):
            for k in range(beats * 4):
                if pat[k % len(pat)] != 'x': continue
                for i in map(int, arg[1]): add(b * beats + k / 4 + h(.006), .19 if ins != 'trombones' else .45, range_(V[b][i]), 74 + 14 * (k % 4 == 0) + 8 * (k == 0) + rnd.uniform(-5, 5))
    elif nom == 'arp':
        st = arg[0]
        for b, (r, q, ba) in enumerate(ch):
            t = b * beats; ton = lambda i, base: base + r + q[i % len(q)] + 12 * (i // len(q)); base = 48 if r < 8 else 36
            if st == 'harpe':
                for i in range(beats * 2): add(t + i / 2 + h(), 1.4, range_(ton((0,2,3,4,5,4,3,2)[i % 8], base)), 66 + 10 * (i == 0) + rnd.uniform(-6, 6))
            elif st == 'vague': # altos ou violons : croches liées qui montent et descendent
                v = V[b]; m = (v[1], v[2], v[3], v[2]) if b % 2 == 0 else (v[2], v[3], v[2], v[1])
                for i in range(beats * 2): add(t + i / 2 + h(), .54, range_(m[i % 4]), 70 + 7 * (i % 4 == 0) + rnd.uniform(-4, 4))
            elif st == 'goutte':
                for i in range(beats): 
                    if (i + b) % 4 != 3: add(t + i + (.5 if (i + b) % 3 == 1 else 0) + h(), 1.6, range_(ton((3,5,4,7)[(i + b) % 4], 60 if r < 8 else 48)), 62 + rnd.uniform(-8, 8))
            elif st == 'valse':
                for i in range(1, beats):
                    for j in (1, 2, 3): add(t + i + j * .012 + h(.006), .5, range_(V[b][j]), 62 + rnd.uniform(-5, 5))
            elif st == 'koto':
                for i in range(beats * 2): add(t + i / 2 + h(), 1.1, range_(ton((0,2,3,5,3,2)[i % 6], base)), 70 + 10 * (i % 4 == 0) + rnd.uniform(-8, 8))
                if b % 4 == 3:
                    for i in range(9): add(t + beats - 1 + i * .09, .6, range_(60 + (r + (0,3,5,7,10)[i % 5]) % 12 + 12 * (i // 5)), 52 + 4 * i)
            elif st == 'picking':
                for i in range(beats * 2): add(t + i / 2 + h(), .9, range_(ton((0,2,3,4,1,3,4,2)[i % 8], 40 if r < 10 else 28)), 72 + 10 * (i % 4 == 0) + rnd.uniform(-7, 7))
            elif st == 'ostinato':
                v = V[b]; m = (v[1], v[2], v[3], v[2], v[1], v[3], v[2], v[3])
                for i in range(beats * 2): add(t + i / 2 + h(.006), .30, range_(m[i % 8]), 70 + 12 * (i % 4 == 0) + rnd.uniform(-5, 5))
    elif nom == 'basse':
        pat = arg[0]; st = beats * 4; pt = [(b, k) for b in range(B) for k in range(st) if pat[k % len(pat)] != '.']
        for z, (b, k) in enumerate(pt):
            r, q, ba = ch[b]; c = pat[k % len(pat)]; pc = {'1': ba, '5': (r + q[2]) % 12, '3': (r + q[1]) % 12}[c]; n = 36 + pc if pc < 8 or ins == 'timbales' else 24 + pc
            t = b * beats + k / 4; nx = pt[z + 1][0] * beats + pt[z + 1][1] / 4 if z + 1 < len(pt) else L; court = fam in ('perc', 'pizz'); add(t + h(.006), .4 if court else (nx - t) * (.98 if nx - t >= 1 else .82), range_(n), 84 + 10 * (k == 0) - 8 * (k % 4 != 0) + rnd.uniform(-4, 4))
    elif nom == 'contre': # contrechant : longues notes de l'accord, en sens contraire de la mélodie, reliées par la gamme
        prev = tess
        for b in range(0, B):
            r, q, _ = ch[b]; pcs = {(r + x) % 12 for x in q}; m = [n for t, d, n in mel if b * beats <= t < (b + 1) * beats]; sens = -np.sign(m[-1] - m[0]) if len(m) > 1 else 0
            c = min((n for n in range(max(lo, tess - 9), min(hi, tess + 10)) if n % 12 in pcs), key=lambda n: abs(n - prev - 2 * sens) + .35 * abs(n - tess) + (4 if n == prev else 0) + (3 if m and n % 12 == m[0] % 12 else 0)); nxp = {(ch[(b + 1) % B][0] + x) % 12 for x in ch[(b + 1) % B][1]}
            but = min((n for n in range(c - 7, c + 8) if n % 12 in nxp and n != c), key=lambda n: abs(n - c)); pas = [n for n in range(min(c, but) + 1, max(c, but)) if n % 12 in G]; actif = beats >= 3 and (b % 2 == 1 or (m and len(m) <= 2))
            if actif:
                a = beats - 1 if beats == 3 else 2; add(b * beats + h(), a * 1.02, c, 76); suite = (pas or [next((n for n in range(c + 1, c + 4) if n % 12 in G), c)])[:1 if beats == 3 else 2]; suite = suite if but > c else suite[::-1]
                if beats == 4 and len(suite) == 1: suite = [min((n for n in range(c - 5, c + 6) if n % 12 in pcs and n != c), key=lambda n: abs(n - but)), suite[0]]
                for j, n in enumerate(suite): add(b * beats + a + j + h(), 1.02, range_(n), 72)
            else: add(b * beats + h(), beats * 1.02, c, 76)
            prev = but
    elif nom == 'traits': # les bois filent vers la phrase suivante
        for b in range(7, B, 8):
            pcs = sorted(G); cible = next((n for t, d, n in mel if t >= ((b + 1) % B) * beats), 72); c = range_(cible + 12 if cible + 12 <= hi else cible); g = [n for n in range(c - 24, c) if n % 12 in G][-8:]
            for i, n in enumerate(g): add((b + 1) * beats - 2 + i / 4 + h(.006), .27, max(lo, n), 54 + 4 * i)
    elif nom == 'gliss':
        for b in range(7, B, 8):
            r, q, _ = ch[(b + 1) % B]; g = [n for n in range(48, 89) if (n % 12) in G]
            for i, n in enumerate(g): add((b + 1) * beats - 2 + 2 * i / len(g), 1.2, n, 40 + 30 * i / len(g))
    elif nom == 'roulement':
        for b in range(7, B, 8):
            n = range_(36 + ch[(b + 1) % B][2])
            for i in range(24): add((b + 1) * beats - 2 + i / 12, .12, n, 30 + 2.4 * i)
            add(((b + 1) % B) * beats, 1, n, 92)
    elif nom == 'vague':
        for b in range(7, B, 8): add((b + 1) * beats - 2.2, 2.2, 60, 78)
    elif nom == 'perc':
        pat = arg[0]
        for b in range(B):
            for k in range(beats * 4):
                c = pat[k % len(pat)]
                if c == '.' or (c in 'Cc' and b % 8): continue
                add(b * beats + k / 4 + h(.005), .3, D[c], 78 + 12 * (k % 4 == 0) + rnd.uniform(-6, 6))
            if 'S' in pat and b % 8 == 7:
                for i in range(8): add((b + 1) * beats - 1 + i / 8, .1, D['S'], 46 + 5 * i)
    return [e for e in ev if mes0 * beats - .1 <= e[0] < mes1 * beats - .02]
# ---------------------------------------------------------------- son
def rendre(ins, ev, bpm, duree, d, cle):
    mf = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mf.tracks.append(tr); c = 9 if ins == 'percu' else 0; ms = [(0, 0, mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))), (0, 0, mido.Message('program_change', channel=c, program=I[ins][0]))]
    for t, u, n, v in ev:
        a = max(1, round(t * TPB)); ms.append((a, 2, mido.Message('note_on', channel=c, note=max(0, min(127, n)), velocity=max(1, min(127, int(v)))))); ms.append((a + max(20, round(u * TPB)), 1, mido.Message('note_off', channel=c, note=max(0, min(127, n)))))
    ms.append((round((duree * bpm / 60) * TPB), 3, mido.Message('control_change', channel=c, control=11, value=127))); ms.sort(key=lambda m: (m[0], m[1])); last = 0
    for t, _, m in ms: tr.append(m.copy(time=t - last)); last = t
    f = os.path.join(d, cle); mf.save(f + '.mid'); subprocess.run(['fluidsynth', '-ni', '-R', '0', '-C', '0', '-r', str(SR), '-g', '0.5', '-o', 'synth.polyphony=256', '-F', f + '.wav', '-O', 'float', SF, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x = wavfile.read(f + '.wav')[1].astype(np.float32); os.remove(f + '.wav'); n = int(duree * SR); x = x[:n] if len(x) >= n else np.pad(x, ((0, n - len(x)), (0, 0))); return x
def etagere(x, f, g): # filtre en plateau dans l'aigu
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w); al = s / 2 * np.sqrt(2); q = 2 * np.sqrt(A) * al
    b = [A * ((A + 1) + (A - 1) * c + q), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - q)]; a = [(A + 1) - (A - 1) * c + q, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - q]; return signal.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)
def cloche(x, f, g, Q=.9):
    if not g: return x
    A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / 2 / Q; c = np.cos(w); b = np.array([1 + al * A, -2 * c, 1 - al * A]); a = np.array([1 + al / A, -2 * c, 1 - al / A]); return signal.lfilter(b / a[0], a / a[0], x, axis=0)
def salle(seed=7): # réponse d'une salle de concert : premières réflexions, puis une queue plus courte dans l'aigu
    r = np.random.default_rng(seed); n = int(3.2 * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    for lo, hi, rt, g in ((90, 300, 2.5, .85), (300, 1200, 2.3, 1), (1200, 3500, 1.7, .62), (3500, 8000, 1.0, .26)): ir += signal.sosfilt(signal.butter(2, (lo, hi), 'band', fs=SR, output='sos'), r.standard_normal((n, 2)), axis=0) * (10 ** (-3 * t / rt))[:, None] * g
    ir *= (1 - np.exp(-t / .030))[:, None]; pre = int(.024 * SR); ir = np.pad(ir, ((pre, 0), (0, 0)))
    for k in range(9): ir[int(r.uniform(.011, .070) * SR), k % 2] += r.uniform(-1, 1) * 3.0
    return ir / np.sqrt((ir ** 2).sum() / 2)
def niveau(x): # puissance moyenne des moments où le pupitre joue, pondérée comme l'oreille
    y = signal.sosfilt(signal.butter(1, 180, 'high', fs=SR, output='sos'), x.mean(axis=1)); m = len(y) // 8820; e = (y[:m * 8820].reshape(m, -1) ** 2).mean(axis=1); s = e.max() * 10 ** -2.6; return 10 * np.log10(e[e > s].mean() + 1e-12)
def fabrique(nom, S):
    rnd = random.Random(nom); beats, bpm = S['beats'], S['bpm']; tr, passes = ORCH[nom]; ch = [accord(x, tr) for x in S['accords'].split()]; mel = []; t = 0; beat = 60 / bpm
    for x in S['melodie'].replace('- :', '-:').replace('|', ' ').split():
        n, d = x.split(':'); d = 1 / 3 if d == 't' else float(d)
        if n != '-': q, i = note(n); mel.append((t, d, q + 12 * (int(n[i:]) + 1) + tr))
        t += d
    assert abs(t - len(ch) * beats) < .01, nom
    ni = S.get('intro', 0); G = gamme(ch, mel); V = voix4(ch); pre = 4; secs = [] # (début en temps, passage, première et dernière mesure de la partition, mesures à taire)
    if ni: # introduction, puis boucle : le jeu reprend au début du deuxième passage de la boucle, qui suit la même fin
        T = pre * beats; secs.append((T, 0, 0, ni)); T += ni * beats
        for k in (1, 2, 1): secs.append((T, k, ni, len(ch))); T += (len(ch) - ni) * beats
        # intro, A, B, A : on boucle de la fin du second A vers B
    else:
        secs.append((pre * beats - len(ch) * beats, len(passes) - 1, 0, len(ch))); T = pre * beats # la fin du dernier passage précède le début : sa résonance y est déjà
        for k in range(len(passes)): secs.append((T, k, 0, len(ch))); T += len(ch) * beats
    duree = T * beat + .5; n = int(duree * SR); sec = np.zeros((n, 2)); hall = np.zeros((n, 2)); pistes = {}
    for si, (T0, k, b0, b1) in enumerate(secs):
        c = ch[b0:b1]; m = [(a - b0 * beats, d, x) for a, d, x in mel if b0 * beats <= a + 1e-6 < b1 * beats]; B = b1 - b0
        for vx in passes[k]['voix']:
            ins, role, dB, *mes = vx; m0, m1 = (list(mes) + [0, B][len(mes):])[:2]
            for (t, d, x, v) in ecrire(role, ins, c, m, V[b0:b1], G, beats, rnd, m0, min(m1, B)):
                if T0 + t < -.5: continue
                pistes.setdefault((ins, role), ([], []))[0].append((max(0, T0 + t), d, x, v))
            if role not in ('gliss', 'roulement', 'vague', 'traits'): pistes.setdefault((ins, role), ([], []))[1].append(((T0 + m0 * beats) * beat, (T0 + min(m1, B) * beats) * beat, dB, m0 > 0))
            else: pistes.setdefault((ins, role), ([], []))[1].append((T0 * beat, (T0 + B * beats) * beat, dB, False))
    # nuance générale : du début à la fin de chaque passage, avec une respiration toutes les huit mesures
    tps = np.arange(0, n, 441) / SR; nu = np.zeros(len(tps))
    for T0, k, b0, b1 in secs:
        a, z = passes[k]['dyn']; t0, t1 = T0 * beat, (T0 + (b1 - b0) * beats) * beat; w = (tps >= t0) & (tps < t1); u = (tps[w] - t0) / (t1 - t0); ph = ((tps[w] - t0) / (8 * beats * beat)) % 1; nu[w] = .48 * (a + (z - a) * u) - 1.4 * (1 - np.sin(np.pi * np.clip(ph * 1.15, 0, 1)) ** .7)
    if len(passes) and not ni: # retour en douceur vers le premier passage, sur les quatre dernières mesures
        f = (T - pre * beats) * beat; w = (tps >= f) & (tps < T * beat); a = .48 * passes[0]['dyn'][0] - 1.2; u = (tps[w] - f) / (T * beat - f); nu[w] = nu[w] * (1 - u) + a * u; w = tps < pre * beats * beat; u = tps[w] / (pre * beats * beat); nu[w] = nu[w] * (1 - u) + a * u
    nu = np.convolve(np.pad(nu, 40, mode='edge'), np.ones(81) / 81, 'valid'); part = [np.zeros((n, 2)), np.zeros((n, 2))]
    with tempfile.TemporaryDirectory() as d:
        for i, ((ins, role), (ev, plages)) in enumerate(pistes.items()):
            if not ev: continue
            x = rendre(ins, ev, bpm, duree, d, str(i)); prog, fam, pan, *_ = I[ins]; (f1, g1), (f2, g2), lp, envoi = TIMBRE[fam]; x = x - x.mean(axis=0); x = cloche(etagere(x, f1, g1), f2, g2); x = signal.sosfilt(signal.butter(2, lp, 'low', fs=SR, output='sos'), x, axis=0)
            if ins not in ('basses', 'contrebasse', 'tuba', 'timbales', 'taiko', 'percu', 'celli', 'trombones', 'basson'): x = signal.sosfilt(signal.butter(2, 110, 'high', fs=SR, output='sos'), x, axis=0)
            gain = np.full(len(tps), -90.); 
            for t0, t1, dB, entree in plages:
                w = (tps >= t0 - .12) & (tps < t1 + .4); g = np.full(w.sum(), float(dB) - (0 if role.startswith('mel') else 1.3))
                if entree: g -= 9 * np.clip(1 - (tps[w] - t0) / (2 * beats * beat), 0, 1) # une entrée se fait sur deux mesures
                gain[w] = np.maximum(gain[w], g)
            lin = 10 ** ((gain + nu - 23 - niveau(x)) / 20); lin = np.convolve(np.pad(lin, 5, mode='edge'), np.ones(11) / 11, 'valid'); g = np.interp(np.arange(n) / SR, tps, lin)[:, None]; mono = x.mean(axis=1, keepdims=True); large = x - mono; an = (pan + 1) * np.pi / 4; y = (mono * np.array([[np.cos(an), np.sin(an)]]) * 1.35 + large * .45) * g
            sec += y; hall += y * envoi; part[0 if role.startswith('mel') else 1] += y
        mix = sec + signal.oaconvolve(hall, salle(), axes=0)[:n] * 1.0; mix = signal.sosfilt(signal.butter(2, 32, 'high', fs=SR, output='sos'), mix, axis=0); mix = etagere(cloche(mix, 300, -1.5, .8), 7000, .5)
        a = int(pre * beats * beat * SR); z = int(T * beat * SR); m = int(.030 * SR); w = (.5 - .5 * np.cos(np.pi * np.arange(m) / m))[:, None]; rep = a + (int(len(ch) * beats * beat * SR) if ni else 0); mix[z - m:z] = mix[z - m:z] * (1 - w) + mix[rep - m:rep] * w; mix = mix[a:z]; pk = np.abs(mix).max(); wavfile.write(d + '/m.wav', SR, (mix / pk * .9).astype(np.float32)); lo = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', d + '/m.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; res = lo[lo.rindex('Summary'):]; L_ = float(res.split('I:')[1].split('LUFS')[0]); lra = float(res.split('LRA:')[1].split('LU')[0])
        sortie = os.environ.get('EFFY_MUSIQUE', os.path.join(R, 'data/musique')); os.makedirs(sortie, exist_ok=True); f = os.path.join(sortie, nom + '.ogg'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', d + '/m.wav', '-af', f'volume={-17.5 - L_:.2f}dB,alimiter=limit=0.90:level=0:attack=8:release=120', '-ar', '44100', '-c:a', 'libvorbis', '-q:a', '4', '-metadata', 'title=' + nom, '-metadata', 'artist=RezoPC', '-metadata', "album=Effy's Adventure", f], check=True)
    eq = []
    for T0, k, b0, b1 in secs[1:] if not ni else secs: # équilibre mesuré, passage par passage
        i0, i1 = int(T0 * beat * SR), int((T0 + (b1 - b0) * beats) * beat * SR); eq.append('%+.0f' % (niveau(part[0][i0:i1]) - niveau(part[1][i0:i1])))
    if ni: # une ligne par morceau ; les autres restent
        bf = os.path.join(sortie, 'boucles.txt'); av = [l for l in (open(bf, encoding='utf8').read().splitlines() if os.path.exists(bf) else []) if l and l[0] != '#' and l.split()[0] != nom]
        open(bf, 'w', encoding='utf8').write('\n'.join(['# morceau : seconde où reprendre la boucle'] + sorted(av + [f'{nom} {len(ch) * beats * beat:.4f}'])) + '\n')
    print(f'{nom:10s} {(z - a) / SR:6.1f} s  {len(pistes)} pistes  nuance {lra:.1f} LU  mélodie {" ".join(eq)} dB  {os.path.getsize(f) / 1e6:.2f} Mo', flush=True)
if __name__ == '__main__':
    S = json.load(open(os.path.join(R, 'tools/fabrique/partitions.json'), encoding='utf8'))
    for n in (sys.argv[1:] or S): fabrique(n, S[n])
