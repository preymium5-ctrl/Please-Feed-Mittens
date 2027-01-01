"""The three words of the chase, in the boy's own crayons, each drawn twice so that the lines tremble.   python tools/trailer/cards.py -> art/trailer/word{0,1,2}{a,b}.png"""
import sys, subprocess, numpy as np
from drawing import *
WORDS = ('TAKBO!', 'TAGO!', 'DASAL!')
def child(s, x, y, h, run=False):
    r = h * .14; c = y - h + r; b = y - h + 2 * r; p = y - h * .38; s.ring(x, c, r, r, 9, K); [s.ring(x + q * r * .36, c - 4, 4, 6, 7, K, .9) for q in (-1, 1)]; s.ring(x, c + r * .48, r * .22, r * .28, 6, RED, .9); s.hatch((x - h * .11, b, x + h * .11, p), (96, 96, 104), 15, 1.2, 13, .6); s.wax([(x - h * .11, b), (x + h * .11, b), (x + h * .12, p), (x - h * .12, p), (x - h * .11, b)], 8, K)
    if run: [s.wax(q, 15, (70, 70, 78)) for q in ([(x, p), (x + h * .17, p + h * .12), (x + h * .10, y)], [(x, p), (x - h * .10, p + h * .16), (x - h * .30, p + h * .14)])]; [s.wax(q, 9, K) for q in ([(x + h * .10, b + 16), (x + h * .28, b - h * .02), (x + h * .40, b - h * .12)], [(x - h * .10, b + 16), (x - h * .27, b + h * .10), (x - h * .36, b - h * .02)])]
    else: [(s.wax([(x + q * h * .05, p), (x + q * h * .07, y)], 15, (70, 70, 78)), s.wax([(x + q * h * .11, b + 12), (x + q * h * .17, b + h * .15), (x + q * h * .03, c + r * .5)], 9, K)) for q in (-1, 1)]
def card(i, v):
    s = Sheet(40 + 7 * i + v); G = 1010; f = ImageFont.truetype('C:/Windows/Fonts/Inkfree.ttf', 400); n = f.getlength(WORDS[i]) * 1.03
    if i == 0:
        for k in range(5): s.wax([(60 + k * 90, G - 60 - k * 70), (420 + k * 60, G - 74 - k * 70)], 7, K, .5)
        child(s, 1700, G, 300, True); tall(s, 1290, G + 40, 640, [[(1300, 640), (1400, 560), (1520, 620)], [(1300, 690), (1430, 720), (1530, 770)]], True, 21 + v, .9); s.text(90, 520, WORDS[i], 272, RED, -.05, .07)
    elif i == 1:
        x0, x1, y0 = 1330, 1680, 430; s.hatch((x0, y0, x1, G), (52, 34, 24), 20, 1.3, 15, .85); [s.wax([(a, y0), (a, G)], 15, BRN) for a in (x0, x1, (x0 + x1) / 2)]; s.wax([(x0, y0), (x1, y0)], 15, BRN); s.wax([(x0, G), (x1, G)], 15, BRN)
        for q in (-1, 1): s.ring(1590 + q * 26, 640, 13, 15, 12, (244, 240, 226), 1.); s.ring(1590 + q * 26, 642, 3, 3, 7, K, 1.)
        tall(s, 1160, G + 30, 690, [[(1150, 620), (1230, 560), (1318, 590)], [(1150, 680), (1240, 700), (1322, 680)]], True, 31 + v, .9); s.text(90, 510, WORDS[i], 300, RED, -.05, .07)
    else:
        for a, w in (([(1560, 400), (1560, 1000)], 66), ([(1380, 590), (1740, 590)], 60)): [s.wax([(x + d, y + d * .4) for x, y in a], 26, YEL if k % 3 else ORG, .9, 4) for k, d in enumerate(np.linspace(-w / 2, w / 2, 7))]
        for k in range(14): t = k / 14 * 6.28 + .2; s.wax([(1560 + 250 * np.cos(t), 590 + 250 * np.sin(t)), (1560 + (330 + 30 * (k % 2)) * np.cos(t), 590 + (330 + 30 * (k % 2)) * np.sin(t))], 10, YEL, .7)
        s.text(170, 480, WORDS[i], 330, RED, -.05, .06)
    s.save(f'word{i}{"ab"[v]}.png')
if __name__ == '__main__':
    if len(sys.argv) > 1: card(int(sys.argv[1]), int(sys.argv[2])); sys.exit()
    P = [subprocess.Popen([sys.executable, __file__, str(i), str(v)]) for i in range(3) for v in (0, 1)]; assert not any(p.wait() for p in P)
