"""The 1:30 trailer's timeline: everything the sound and the picture share. The idea: a game of tagu-taguan (hide-and-seek). She counts to ten with her face to the wall;
at every number she has found somebody, and she says the next number in the voice of the one she has just found. Then it is your turn to hide.
(The 90 s trailer before this one, with its tools: art/old/trailer_90s)"""
import json
from pathlib import Path
SHOTS = Path(__file__).resolve().parents[2] / 'art/trailer/shots'; NAR = Path(__file__).resolve().parents[2] / 'art/trailer/narration'; B = .4                # B: a beat of the chase (150 a minute)
# name of the moment, shot, in point, length, options. cy: how far the wide picture is moved up (-) or down (+) in the filmed one (pixels, at most 138); rate: how fast it runs; lift: brighter; hit: a blow at the cut; tally: how many marks are on the wall
_ = [
 ('moon', None, 0, 4.8, {}), ('eye', 'eyeout', .30, 4.3, {}), ('scatter', 'scatter', .0, 2.75, {}),
 ('randy', 'randyd', .10, 1.75, {}), ('paper', 'paper', .55, 5.5, dict(rate=1.18)), ('paper2', 'paper2', .30, 2.15, {}),
 ('lisa', 'lisa', .05, 4.65, {}),
 ('c1', 'count1', .05, 1.95, dict(tally=1)), ('f1', 'found1', .62, 2.8, dict(rate=1.22)),
 ('c2', 'count2', .0, 1.0, dict(tally=2)), ('f2', 'found2', .25, 1.5, dict(hit=.3)), ('f2b', 'found2b', .25, 1.3, dict(cy=130, hit=.5)),
 ('c3', 'count3', .0, .95, dict(tally=3)), ('f3', 'found3', .35, 1.5, {}), ('f3b', 'found3b', .02, 1.3, dict(hit=.5)),
 ('c4', 'count4', .0, .9, dict(tally=4)), ('f4', 'found4', .15, 1.5, {}), ('f4b', 'found4b', .35, 1.55, dict(hit=.5)),
 ('c5', 'count5', .0, .85, dict(tally=5)), ('f5', 'found5', .25, .85, dict(hit=.4)), ('f5b', 'found5b', .15, 1.5, {}),
 ('c6', 'count6', .30, 1.0, dict(tally=6)), ('f6', 'found6', .3, 1.75, dict(cy=-120)), ('f6b', 'found6b', .2, 1.85, dict(cy=-60)),
 ('run', 'run', .85, 1.2, dict(hit=.4, whip=1)), ('eats', 'eats', .55, 1.5, dict(hit=.4)),
 ('turn', 'turn', .95, 4.55, {}), ('dark', None, 0, 1.5, {}), ('card', None, 0, 1.7, {}),
 ('closet', 'closet', 2.75, 7.9, {}), ('inside', 'inside', .15, 2.75, {}),
 ('side', 'side', .78, 3 * B, dict(hit=.72)), ('w1', None, 0, B, dict(word=0)), ('stairs', 'stairs', .55, 3 * B, dict(hit=.5)), ('w2', None, 0, B, dict(word=1)), ('charge', 'charge', .45, 2 * B, dict(hit=.6)),
 ('shot', 'shot', 1.15, 2 * B, dict(hit=.5)), ('w3', None, 0, B, dict(word=2)), ('cross', 'cross', .25, 3 * B, {}),
 ('g1', 'gate1', .35, 1.2, dict(hit=.8)), ('g2', 'gate2', 1.25, 1.2, dict(hit=.5)), ('g3', 'gate3', 2.35, 1.5, dict(hit=.6)),
 ('hush', None, 0, .45, {}), ('title', None, 0, 3.3, {}), ('last', 'paper3', .05, 4.3, dict(rate=1.10)), ('end', None, 0, .6, {})]
CUT, T0, t = [], {}, 0.; grid = lambda x: round(x * 30 + 1e-6) / 30             # every cut falls on a whole picture
for n, s, a, d, o in _: T0[n] = grid(t); CUT.append((grid(t), s, a, grid(t + d) - grid(t), dict(o, name=n))); t += d
LEN = grid(t); END = {o['name']: t0 + d for t0, _s, _a, d, o in CUT}; BY = {c[4]['name']: c for c in CUT}
def at(moment, shot_t): c = BY[moment]; return c[0] + (shot_t - c[2]) / c[4].get('rate', 1)      # when something inside a shot happens in the trailer
WINK = T0['moon'] + 4.1; GONE = at('paper2', .70); SLAM = at('paper2', 1.58); CRACKS = [at('turn', x) for x in (1.9, 2.32, 2.68, 3.25)]; SAMPU = at('turn', 4.05); OUT_ = END['turn']       # the moon blinks; the light goes; she is not on the paper any more; her neck; ten; black
PEEK = at('closet', 8.2); EYES = at('inside', 1.05); BITE = at('inside', 2.35); TAYA = at('last', 1.75); HERS = at('last', 3.55); LOFF = at('last', 4.5); SHUT = T0['title'] + 2.7
def said(moment, line):                                  # when a filmed person begins to speak: from the shot's own notes, so sound and mouth agree
    c = BY[moment]; f = SHOTS / f'{c[1]}.json'
    if not f.exists(): return round(c[0] + .1, 3)                                       # not filmed yet
    J = json.loads(f.read_text()); return round(at(moment, next(e['t'] for e in J['ev'] if e.get('f') == 'v_' + line)), 3)
# start, line, how much of it is used, how much of its beginning is left out
def lines(): return [(said('randy', 't1_randy1'), 't1_randy1', 9), (T0['paper'] + 2.25, 't1_randy2', 9), (said('lisa', 't4_lisa1'), 't4_lisa1', 9), (said('f1', 'k2b'), 'k2b', 9), (T0['f6'] + .05, 'f6a', 3.55), (T0['run'] - .1, 'x_run3', 9), (at('closet', 3.3), 'i_seek', 9), (at('closet', 8.45), 'i_sam', 9)]
R = [T0['moon'] + .55, T0['moon'] + 2.2, T0['eye'] + .55, T0['eye'] + 2.15, T0['scatter'] - .45, T0['scatter'] + 1.35]
# the rhyme, the numbers and her: start, recording
TALE = [(r, f'r{i + 1}') for i, r in enumerate(R)] + [(T0['c1'] + .95, 'isa')] + [(T0[c] + .10, w) for c, w in zip(('c2', 'c3', 'c4', 'c5', 'c6'), ('dalawa', 'tatlo', 'apat', 'lima', 'anim'))] + [(T0['run'] + 1.28 - .9, 'pito'), (T0['eats'] + .55, 'walo'), (T0['turn'] + .12, 'siyam'), (SAMPU, 'sampu'), (OUT_ + .12, 'nandiyan'), (T0['card'] - .12, 'hinga'), (at('inside', 1.32), 'huli'), (TAYA - .1, 'taya')]
def subs():
    L = {b: a for a, b, *_u in lines()}; N = {b: a for a, b in TALE}; q = []
    def s(at_, a, b, tl, en): q.append((round(at_ + a, 2), round(at_ + b, 2), tl, en))
    s(R[0], 0, 1.62, 'Tagu-taguan,', 'Hide and seek,'); s(R[1], 0, 1.95, 'maliwanag ang buwan.', 'the moon is bright.'); s(R[2], 0, 1.45, 'Wala sa likod,', 'Nobody behind me,'); s(R[3], 0, 1.55, 'wala sa harap.', 'nobody in front.'); s(R[4], 0, 1.75, 'Pagbilang kong sampu,', 'When I count to ten,'); s(R[5], 0, 1.8, 'nakatago na kayo.', 'you must be hidden.')
    s(L['t1_randy1'], 0, 1.62, 'Gusto mo makita ang drowing ko?', 'Do you want to see my drawing?'); s(L['t1_randy1'], 1.72, 3.75, 'Lahat ng pusa namin, nandoon!', 'All our cats are in it!'); s(L['t1_randy2'], 0, 1.15, '’Yong isa, bago lang.', 'One of them is new.'); s(L['t1_randy2'], 1.25, 3.4, 'Dumating na lang siya bigla isang gabi.', 'It just showed up one night.')
    s(L['t4_lisa1'], 0, 3.0, 'Kapag gabi, huwag kang tatakbo sa dulo ng pasilyo.', 'At night, don’t run to the end of the corridor.'); s(L['t4_lisa1'], 3.1, 4.5, 'Magtago ka agad.', 'Hide right away.')
    for w, tl, en, d in (('isa', 'Isa.', 'One.', .8), ('dalawa', 'Dalawa.', 'Two.', .8), ('tatlo', 'Tatlo.', 'Three.', .8), ('apat', 'Apat.', 'Four.', .75), ('lima', 'Lima.', 'Five.', .7), ('anim', 'Anim.', 'Six.', .8), ('walo', 'Walo.', 'Eight.', .85), ('siyam', 'Siyam.', 'Nine.', 1.), ('sampu', 'Sampu.', 'Ten.', .95)): s(N[w], 0, d, tl, en)
    s(L['k2b'], 0, 1.9, 'Bakit... bakit nakatayo ka?', 'Why... why are you standing up?'); s(L['f6a'], 0, 1.75, 'Lisa... anak...', 'Lisa... my child...'); s(L['f6a'], 1.8, 3.5, 'buksan mo ang pinto...', 'open the door...'); s(L['x_run3'], 0, 1.2, 'Magtago ka na, bilis!', 'Hide, hurry!')
    s(N['nandiyan'], 0, 1.5, 'Nandiyan na ako.', 'Here I come.'); s(L['i_seek'], 0, 1.8, 'Nasaan ka...', 'Where are you...'); s(L['i_sam'], 0, 2.1, 'Naririnig kita...', 'I can hear you...'); s(N['huli'], 0, 1.0, 'Huli ka.', 'Found you.'); s(N['taya'], 0, 1.6, 'Ikaw na... ang taya.', 'Now you’re it.')
    q.sort(); return [(a, min(b, q[i + 1][0]) if i + 1 < len(q) else b, tl, en) for i, (a, b, tl, en) in enumerate(q)]
if __name__ == '__main__':
    for c in CUT: print(f'{c[0]:6.2f} {c[3]:5.2f}', c[4]['name'])
    print('length', LEN, 'the moon blinks', WINK)
    try: print(lines()); [print(q) for q in subs()]
    except Exception as e: print('not filmed yet:', e)
