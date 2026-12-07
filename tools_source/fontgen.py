"""Indigo Cube Sans: an original wide, rounded sans drawn from stroke skeletons.

Each glyph is a set of centre-line strokes. Strokes are rasterised with round caps
and joins at high resolution, traced back to outlines with OpenCV and written as a
TrueType font with fontTools. Usage: python3 fontgen.py OUT_DIR
"""
import math
import sys

import cv2
import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

UPM = 1000
CAP, XH, ASC, DESC = 700, 500, 740, -210
S = 3  # raster pixels per font unit


# ---------- skeleton helpers ----------
def L(*pts):
    return [list(pts)]


def arc(cx, cy, rx, ry, a0, a1, n=None):
    n = n or max(8, int(abs(a1 - a0) / 4))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def O(cx, cy, rx, ry):
    return [arc(cx, cy, rx, ry, 0, 360, 96)]


def A(cx, cy, rx, ry, a0, a1):
    return [arc(cx, cy, rx, ry, a0, a1)]


def chain(*parts):
    """Join point lists / polylines into one continuous stroke."""
    out = []
    for p in parts:
        out.extend(p)
    return [out]


def dot(x, y):
    return [[(x, y)]]


# ---------- glyph skeletons: return (strokes, skeleton width) ----------
def G(w, *strokes):
    s = []
    for st in strokes:
        s.extend(st)
    return s, w


def upper():
    g = {}
    g['A'] = G(600, L((0, 0), (300, CAP), (600, 0)), L((105, 245), (495, 245)))
    g['B'] = G(500, chain([(0, 0), (0, CAP), (300, CAP)], arc(300, 535, 165, 165, 90, -90), [(0, 370)]),
               chain([(0, 370), (310, 370)], arc(310, 185, 185, 185, 90, -90), [(0, 0)]))
    g['C'] = G(560, A(300, 350, 300, 350, 48, 312))
    g['D'] = G(560, chain([(0, 0), (0, CAP), (210, CAP)], arc(210, 350, 350, 350, 90, -90), [(0, 0)]))
    g['E'] = G(460, L((460, CAP), (0, CAP), (0, 0), (460, 0)), L((0, 360), (380, 360)))
    g['F'] = G(440, L((440, CAP), (0, CAP), (0, 0)), L((0, 360), (380, 360)))
    g['G'] = G(600, chain(arc(300, 350, 300, 350, 45, 360), [(330, 350)]))
    g['H'] = G(540, L((0, 0), (0, CAP)), L((540, 0), (540, CAP)), L((0, 360), (540, 360)))
    g['I'] = G(0, L((0, 0), (0, CAP)))
    g['J'] = G(400, chain([(400, CAP), (400, 230)], arc(200, 230, 200, 230, 0, -180)))
    g['K'] = G(500, L((0, 0), (0, CAP)), L((500, CAP), (0, 250)), L((175, 410), (500, 0)))
    g['L'] = G(430, L((0, CAP), (0, 0), (430, 0)))
    g['M'] = G(660, L((0, 0), (0, CAP), (330, 230), (660, CAP), (660, 0)))
    g['N'] = G(540, L((0, 0), (0, CAP), (540, 0), (540, CAP)))
    g['O'] = G(640, O(320, 350, 320, 350))
    g['P'] = G(480, chain([(0, 0), (0, CAP), (290, CAP)], arc(290, 520, 190, 180, 90, -90), [(0, 340)]))
    g['Q'] = G(640, O(320, 350, 320, 350), L((400, 170), (640, -40)))
    g['R'] = G(500, chain([(0, 0), (0, CAP), (290, CAP)], arc(290, 520, 190, 180, 90, -90), [(0, 340)]),
               L((260, 340), (500, 0)))
    g['S'] = G(500, chain(arc(250, 527, 235, 173, 25, 270), arc(250, 177, 250, 177, 90, -155)))
    g['T'] = G(560, L((0, CAP), (560, CAP)), L((280, CAP), (280, 0)))
    g['U'] = G(540, chain([(0, CAP), (0, 270)], arc(270, 270, 270, 270, 180, 360), [(540, CAP)]))
    g['V'] = G(600, L((0, CAP), (300, 0), (600, CAP)))
    g['W'] = G(860, L((0, CAP), (200, 0), (430, 560), (660, 0), (860, CAP)))
    g['X'] = G(560, L((0, CAP), (560, 0)), L((560, CAP), (0, 0)))
    g['Y'] = G(580, L((0, CAP), (290, 330), (580, CAP)), L((290, 330), (290, 0)))
    g['Z'] = G(520, L((20, CAP), (520, CAP), (0, 0), (520, 0)))
    return g


def lower():
    g = {}
    bowl = lambda cx, rx: O(cx, 250, rx, 250)
    g['a'] = G(520, bowl(250, 250), L((520, 0), (520, XH)))
    g['b'] = G(520, L((0, ASC), (0, 0)), bowl(270, 250))
    g['c'] = G(480, A(260, 250, 260, 250, 45, 315))
    g['d'] = G(520, bowl(250, 250), L((520, 0), (520, ASC)))
    g['e'] = G(520, chain([(30, 250), (520, 250)], arc(260, 250, 260, 250, 0, 318)))
    g['f'] = G(300, chain([(80, 0), (80, 600)], arc(220, 600, 140, 140, 180, 40)), L((0, XH), (290, XH)))
    g['g'] = G(520, bowl(250, 250), chain([(520, XH), (520, -40)], arc(260, -40, 260, 170, 0, -165)))
    g['h'] = G(480, L((0, 0), (0, ASC)), chain([(0, 260)], arc(240, 260, 240, 240, 180, 0), [(480, 0)]))
    g['i'] = G(0, L((0, 0), (0, XH)), dot(0, 665))
    g['j'] = G(200, chain([(200, XH), (200, -60)], arc(60, -60, 140, 150, 0, -150)), dot(200, 665))
    g['k'] = G(440, L((0, 0), (0, ASC)), L((440, XH), (0, 170)), L((150, 285), (440, 0)))
    g['l'] = G(0, L((0, 0), (0, ASC)))
    g['m'] = G(760, L((0, 0), (0, XH)), chain([(0, 290)], arc(190, 290, 190, 210, 180, 0), [(380, 0)]),
               chain([(380, 290)], arc(570, 290, 190, 210, 180, 0), [(760, 0)]))
    g['n'] = G(480, L((0, 0), (0, XH)), chain([(0, 260)], arc(240, 260, 240, 240, 180, 0), [(480, 0)]))
    g['o'] = G(540, bowl(270, 270))
    g['p'] = G(520, L((0, XH), (0, DESC)), bowl(270, 250))
    g['q'] = G(520, bowl(250, 250), L((520, XH), (520, DESC)))
    g['r'] = G(320, L((0, 0), (0, XH)), chain([(0, 250)], arc(250, 250, 250, 240, 180, 75)))
    g['s'] = G(420, chain(arc(210, 377, 195, 123, 25, 270), arc(210, 127, 210, 127, 90, -155)))
    g['t'] = G(320, chain([(90, 650), (90, 140)], arc(240, 140, 150, 140, 180, 290)), L((0, XH), (300, XH)))
    g['u'] = G(480, chain([(0, XH), (0, 240)], arc(240, 240, 240, 240, 180, 360), [(480, XH)]), L((480, XH), (480, 0)))
    g['v'] = G(500, L((0, XH), (250, 0), (500, XH)))
    g['w'] = G(760, L((0, XH), (180, 0), (380, 420), (580, 0), (760, XH)))
    g['x'] = G(480, L((0, XH), (480, 0)), L((480, XH), (0, 0)))
    g['y'] = G(500, L((0, XH), (250, 0)), L((500, XH), (120, DESC)))
    g['z'] = G(440, L((20, XH), (440, XH), (0, 0), (440, 0)))
    return g


def digits():
    g = {}
    g['0'] = G(500, O(250, 350, 250, 350))
    g['1'] = G(300, L((60, 560), (240, CAP), (240, 0)))
    g['2'] = G(480, chain(arc(240, 480, 225, 220, 160, -20), [(0, 0), (480, 0)]))
    g['3'] = G(470, chain(arc(225, 527, 215, 173, 150, -90)), chain(arc(225, 180, 245, 180, 90, -150)))
    g['4'] = G(520, L((400, 0), (400, CAP), (0, 210), (520, 210)))
    g['5'] = G(480, chain([(460, CAP), (40, CAP), (20, 400)], arc(240, 225, 240, 225, 128, -150)))
    g['6'] = G(500, O(250, 225, 250, 225), chain(arc(470, 360, 470, 340, 180, 115)))
    g['7'] = G(480, L((0, CAP), (480, CAP), (170, 0)))
    g['8'] = G(480, O(240, 527, 205, 173), O(240, 180, 240, 180))
    g['9'] = G(500, O(250, 475, 250, 225), chain(arc(30, 340, 470, 340, 0, -65)))
    return g


def punct():
    g = {}
    g['space'] = G(260)
    g['period'] = G(0, dot(0, 0))
    g['comma'] = G(60, L((60, 10), (0, -120)))
    g['colon'] = G(0, dot(0, 0), dot(0, 440))
    g['semicolon'] = G(60, L((60, 10), (0, -120)), dot(60, 440))
    g['exclam'] = G(0, L((0, CAP), (0, 230)), dot(0, 0))
    g['question'] = G(440, chain(arc(220, 500, 220, 200, 165, -60), [(220, 320), (220, 230)]), dot(220, 0))
    g['quotesingle'] = G(0, L((0, CAP), (0, 500)))
    g['quotedbl'] = G(180, L((0, CAP), (0, 500)), L((180, CAP), (180, 500)))
    g['hyphen'] = G(300, L((0, 300), (300, 300)))
    g['endash'] = G(500, L((0, 300), (500, 300)))
    g['emdash'] = G(900, L((0, 300), (900, 300)))
    g['underscore'] = G(520, L((0, -110), (520, -110)))
    g['parenleft'] = G(140, A(500, 270, 500, 560, 140, 220))
    g['parenright'] = G(140, A(-360, 270, 500, 560, 40, -40))
    g['bracketleft'] = G(160, L((160, 780), (0, 780), (0, -220), (160, -220)))
    g['bracketright'] = G(160, L((0, 780), (160, 780), (160, -220), (0, -220)))
    g['braceleft'] = G(200, L((200, 780), (90, 780), (90, 340), (0, 280), (90, 220), (90, -220), (200, -220)))
    g['braceright'] = G(200, L((0, 780), (110, 780), (110, 340), (200, 280), (110, 220), (110, -220), (0, -220)))
    g['slash'] = G(400, L((0, -120), (400, 760)))
    g['backslash'] = G(400, L((0, 760), (400, -120)))
    g['bar'] = G(0, L((0, 780), (0, -220)))
    g['plus'] = G(460, L((0, 300), (460, 300)), L((230, 70), (230, 530)))
    g['minus'] = G(460, L((0, 300), (460, 300)))
    g['equal'] = G(460, L((0, 390), (460, 390)), L((0, 210), (460, 210)))
    g['less'] = G(420, L((420, 560), (0, 300), (420, 40)))
    g['greater'] = G(420, L((0, 560), (420, 300), (0, 40)))
    g['asterisk'] = G(340, L((170, 700), (170, 420)), L((40, 630), (300, 490)), L((300, 630), (40, 490)))
    g['numbersign'] = G(560, L((170, 0), (250, CAP)), L((370, 0), (450, CAP)), L((40, 460), (560, 460)), L((0, 240), (520, 240)))
    g['percent'] = G(680, O(130, 560, 120, 140), O(550, 140, 120, 140), L((20, 0), (660, CAP)))
    g['ampersand'] = G(600, chain([(600, 0)], arc(200, 520, 150, 170, -55, 230), arc(240, 190, 240, 190, 130, 330), [(600, 360)]))
    g['dollar'] = G(500, chain(arc(250, 527, 235, 173, 25, 270), arc(250, 177, 250, 177, 90, -155)), L((250, 780), (250, -80)))
    g['at'] = G(800, chain(arc(400, 260, 400, 400, -30, 360 - 45), []), O(400, 260, 150, 170), chain([(550, 430), (550, 140)], arc(650, 140, 100, 100, 180, 360)))
    g['asciicircum'] = G(420, L((0, 420), (210, CAP), (420, 420)))
    g['asciitilde'] = G(480, chain(arc(120, 300, 120, 90, 180, 0), arc(360, 300, 120, 90, 180, 360)))
    g['grave'] = G(140, L((0, 760), (140, 640)))
    g['quoteleft'] = G(60, L((60, CAP), (0, 560)), )
    g['quoteright'] = G(60, L((60, CAP), (0, 560)))
    g['quotedblleft'] = G(200, L((60, CAP), (0, 560)), L((200, CAP), (140, 560)))
    g['quotedblright'] = G(200, L((60, CAP), (0, 560)), L((200, CAP), (140, 560)))
    g['ellipsis'] = G(500, dot(0, 0), dot(250, 0), dot(500, 0))
    g['periodcentered'] = G(0, dot(0, 300))
    g['multiply'] = G(380, L((0, 110), (380, 490)), L((380, 110), (0, 490)))
    g['degree'] = G(220, O(110, 590, 110, 110))
    g['copyright'] = G(760, O(380, 350, 380, 380), A(400, 350, 170, 190, 50, 310))
    g['registered'] = G(760, O(380, 350, 380, 380), L((280, 160), (280, 540), (420, 540)), A(420, 450, 90, 90, 90, -90), L((280, 360), (420, 360), (500, 160)))
    g['trademark'] = G(700, L((0, CAP), (260, CAP)), L((130, CAP), (130, 400)), L((360, 400), (360, CAP), (530, 520), (700, CAP), (700, 400)))
    g['exclamdown'] = G(0, L((0, -210), (0, 270)), dot(0, 500))
    g['questiondown'] = G(440, chain([(220, 270), (220, 180)], arc(220, 0, 220, 200, 90, 195 + 90)), dot(220, 500))
    g['star'] = G(620, [[(310 + 310 * math.cos(math.radians(90 + 144 * i)), 330 + 310 * math.sin(math.radians(90 + 144 * i))) for i in range(6)]])
    return g


# accents drawn above a centre x at a given top y
def mark(kind, cx, top):
    if kind == 'acute':
        return L((cx - 50, top + 20), (cx + 70, top + 140))
    if kind == 'grave':
        return L((cx + 50, top + 20), (cx - 70, top + 140))
    if kind == 'circumflex':
        return L((cx - 110, top + 30), (cx, top + 140), (cx + 110, top + 30))
    if kind == 'dieresis':
        return dot(cx - 110, top + 70) + dot(cx + 110, top + 70)
    if kind == 'tilde':
        return chain(arc(cx - 70, top + 70, 70, 50, 180, 0), arc(cx + 70, top + 70, 70, 50, 180, 360))
    if kind == 'cedilla':
        return chain([(cx, 10), (cx, -70)], arc(cx - 40, -70, 70, 60, 0, -150))
    if kind == 'ring':
        return O(cx, top + 95, 70, 70)
    if kind == 'macron':
        return L((cx - 120, top + 80), (cx + 120, top + 80))
    if kind == 'breve':
        return A(cx, top + 130, 110, 100, 200, 340)
    if kind == 'caron':
        return L((cx - 110, top + 140), (cx, top + 30), (cx + 110, top + 140))
    if kind == 'dot':
        return dot(cx, top + 80)
    if kind == 'dblacute':
        return L((cx - 110, top + 20), (cx - 20, top + 140)) + L((cx + 60, top + 20), (cx + 150, top + 140))
    if kind == 'commabelow':
        return L((cx + 30, -70), (cx - 20, -190))
    raise ValueError(kind)


def ogonek(w):
    x = w - 60
    return chain([(x, 0)], arc(x - 40, -80, 80, 80, 90, 270), [(x + 30, -160)])


# Latin Extended-A and a few others, built from Unicode decompositions
MARKS = {0x300: 'grave', 0x301: 'acute', 0x302: 'circumflex', 0x303: 'tilde', 0x304: 'macron', 0x306: 'breve',
         0x307: 'dot', 0x308: 'dieresis', 0x30A: 'ring', 0x30B: 'dblacute', 0x30C: 'caron', 0x326: 'commabelow',
         0x327: 'cedilla', 0x328: 'ogonek'}


def extended(g):
    import unicodedata
    out, cmap = {}, {}
    cps = list(range(0x100, 0x180)) + [0x218, 0x219, 0x21A, 0x21B]
    for cp in cps:
        dec = unicodedata.decomposition(chr(cp)).split()
        if len(dec) != 2 or dec[0].startswith('<'):
            continue
        base, mk = chr(int(dec[0], 16)), MARKS.get(int(dec[1], 16))
        if mk is None or base not in g:
            continue
        bname = 'dotlessi' if base == 'i' and mk not in ('ogonek', 'dot') else base
        if base == 'j':
            bname = 'dotlessj'
        strokes, w = g[bname]
        top = (CAP if base.isupper() else (ASC if base in 'bdhkl' else XH)) + 50
        if mk == 'ogonek':
            extra = ogonek(w)
        elif mk == 'caron' and base in 'dlLt':
            extra = L((w + 110, ASC if base != 't' else 650), (w + 70, (ASC if base != 't' else 650) - 130))
            w += 110
        elif mk in ('cedilla', 'commabelow'):
            extra = mark(mk, w / 2, 0)
        else:
            extra = mark(mk, w / 2, top)
        name = f'uni{cp:04X}'
        out[name] = (strokes + extra, w)
        cmap[cp] = name
    # letters with strokes and ligatures
    out['uni0110'] = (g['D'][0] + L((-70, 360), (180, 360)), g['D'][1]); cmap[0x110] = 'uni0110'
    out['uni0111'] = (g['d'][0] + L((390, 620), (650, 620)), g['d'][1] + 40); cmap[0x111] = 'uni0111'
    out['uni0141'] = (g['L'][0] + L((-80, 240), (170, 420)), g['L'][1]); cmap[0x141] = 'uni0141'
    out['uni0142'] = (g['l'][0] + L((-110, 300), (110, 460)), 110); cmap[0x142] = 'uni0142'
    out['uni0126'] = (g['H'][0] + L((-60, 560), (600, 560)), g['H'][1]); cmap[0x126] = 'uni0126'
    out['uni0127'] = (g['h'][0] + L((-80, 620), (220, 620)), g['h'][1]); cmap[0x127] = 'uni0127'
    out['uni0166'] = (g['T'][0] + L((130, 360), (430, 360)), g['T'][1]); cmap[0x166] = 'uni0166'
    out['uni0167'] = (g['t'][0] + L((0, 260), (200, 260)), g['t'][1]); cmap[0x167] = 'uni0167'
    out['uni00DF'] = (chain([(0, 0), (0, 560)], arc(200, 560, 200, 180, 180, -40), arc(260, 190, 220, 190, 70, -110)), 480)
    cmap[0xDF] = 'uni00DF'
    out['uni00D8'] = (g['O'][0] + L((20, -30), (620, 730)), g['O'][1]); cmap[0xD8] = 'uni00D8'
    out['uni00F8'] = (g['o'][0] + L((20, -30), (520, 530)), g['o'][1]); cmap[0xF8] = 'uni00F8'
    out['uni00C6'] = (L((0, 0), (380, CAP), (800, CAP)) + L((380, CAP), (380, 0), (800, 0)) + L((380, 360), (740, 360))
                      + L((150, 280), (380, 280)), 800); cmap[0xC6] = 'uni00C6'
    out['uni00E6'] = (O(220, 250, 220, 250) + chain([(470, 250), (900, 250)], arc(680, 250, 220, 250, 0, 318)), 900)
    cmap[0xE6] = 'uni00E6'
    out['uni0152'] = (O(320, 350, 320, 350) + L((960, CAP), (560, CAP), (560, 0), (960, 0)) + L((560, 360), (900, 360)), 960)
    cmap[0x152] = 'uni0152'
    out['uni0153'] = (O(250, 250, 250, 250) + chain([(520, 250), (980, 250)], arc(750, 250, 230, 250, 0, 318)), 980)
    cmap[0x153] = 'uni0153'
    return out, cmap


ACCENTED = {
    'Agrave': ('A', 'grave'), 'Aacute': ('A', 'acute'), 'Acircumflex': ('A', 'circumflex'), 'Atilde': ('A', 'tilde'),
    'Adieresis': ('A', 'dieresis'), 'Aring': ('A', 'ring'), 'Egrave': ('E', 'grave'), 'Eacute': ('E', 'acute'),
    'Ecircumflex': ('E', 'circumflex'), 'Edieresis': ('E', 'dieresis'), 'Igrave': ('I', 'grave'), 'Iacute': ('I', 'acute'),
    'Icircumflex': ('I', 'circumflex'), 'Idieresis': ('I', 'dieresis'), 'Ntilde': ('N', 'tilde'), 'Ograve': ('O', 'grave'),
    'Oacute': ('O', 'acute'), 'Ocircumflex': ('O', 'circumflex'), 'Otilde': ('O', 'tilde'), 'Odieresis': ('O', 'dieresis'),
    'Ugrave': ('U', 'grave'), 'Uacute': ('U', 'acute'), 'Ucircumflex': ('U', 'circumflex'), 'Udieresis': ('U', 'dieresis'),
    'Yacute': ('Y', 'acute'), 'Ccedilla': ('C', 'cedilla'), 'ccedilla': ('c', 'cedilla'),
    'agrave': ('a', 'grave'), 'aacute': ('a', 'acute'), 'acircumflex': ('a', 'circumflex'), 'atilde': ('a', 'tilde'),
    'adieresis': ('a', 'dieresis'), 'aring': ('a', 'ring'), 'egrave': ('e', 'grave'), 'eacute': ('e', 'acute'),
    'ecircumflex': ('e', 'circumflex'), 'edieresis': ('e', 'dieresis'), 'igrave': ('dotlessi', 'grave'),
    'iacute': ('dotlessi', 'acute'), 'icircumflex': ('dotlessi', 'circumflex'), 'idieresis': ('dotlessi', 'dieresis'),
    'ntilde': ('n', 'tilde'), 'ograve': ('o', 'grave'), 'oacute': ('o', 'acute'), 'ocircumflex': ('o', 'circumflex'),
    'otilde': ('o', 'tilde'), 'odieresis': ('o', 'dieresis'), 'ugrave': ('u', 'grave'), 'uacute': ('u', 'acute'),
    'ucircumflex': ('u', 'circumflex'), 'udieresis': ('u', 'dieresis'), 'yacute': ('y', 'acute'), 'ydieresis': ('y', 'dieresis'),
}

UNI = {'space': 0x20, 'exclam': 0x21, 'quotedbl': 0x22, 'numbersign': 0x23, 'dollar': 0x24, 'percent': 0x25,
       'ampersand': 0x26, 'quotesingle': 0x27, 'parenleft': 0x28, 'parenright': 0x29, 'asterisk': 0x2A, 'plus': 0x2B,
       'comma': 0x2C, 'hyphen': 0x2D, 'period': 0x2E, 'slash': 0x2F, 'colon': 0x3A, 'semicolon': 0x3B, 'less': 0x3C,
       'equal': 0x3D, 'greater': 0x3E, 'question': 0x3F, 'at': 0x40, 'bracketleft': 0x5B, 'backslash': 0x5C,
       'bracketright': 0x5D, 'asciicircum': 0x5E, 'underscore': 0x5F, 'grave': 0x60, 'braceleft': 0x7B, 'bar': 0x7C,
       'braceright': 0x7D, 'asciitilde': 0x7E, 'exclamdown': 0xA1, 'copyright': 0xA9, 'registered': 0xAE,
       'degree': 0xB0, 'periodcentered': 0xB7, 'questiondown': 0xBF, 'multiply': 0xD7, 'endash': 0x2013,
       'emdash': 0x2014, 'quoteleft': 0x2018, 'quoteright': 0x2019, 'quotedblleft': 0x201C, 'quotedblright': 0x201D,
       'ellipsis': 0x2026, 'trademark': 0x2122, 'star': 0x2605, 'minus': 0x2212, 'dotlessi': 0x131}
LATIN1 = {'Agrave': 0xC0, 'Aacute': 0xC1, 'Acircumflex': 0xC2, 'Atilde': 0xC3, 'Adieresis': 0xC4, 'Aring': 0xC5,
          'Egrave': 0xC8, 'Eacute': 0xC9, 'Ecircumflex': 0xCA, 'Edieresis': 0xCB, 'Igrave': 0xCC, 'Iacute': 0xCD,
          'Icircumflex': 0xCE, 'Idieresis': 0xCF, 'Ntilde': 0xD1, 'Ograve': 0xD2, 'Oacute': 0xD3, 'Ocircumflex': 0xD4,
          'Otilde': 0xD5, 'Odieresis': 0xD6, 'Ugrave': 0xD9, 'Uacute': 0xDA, 'Ucircumflex': 0xDB, 'Udieresis': 0xDC,
          'Yacute': 0xDD, 'Ccedilla': 0xC7, 'ccedilla': 0xE7, 'agrave': 0xE0, 'aacute': 0xE1, 'acircumflex': 0xE2, 'atilde': 0xE3, 'adieresis': 0xE4,
          'aring': 0xE5, 'egrave': 0xE8, 'eacute': 0xE9, 'ecircumflex': 0xEA, 'edieresis': 0xEB, 'igrave': 0xEC,
          'iacute': 0xED, 'icircumflex': 0xEE, 'idieresis': 0xEF, 'ntilde': 0xF1, 'ograve': 0xF2, 'oacute': 0xF3,
          'ocircumflex': 0xF4, 'otilde': 0xF5, 'odieresis': 0xF6, 'ugrave': 0xF9, 'uacute': 0xFA, 'ucircumflex': 0xFB,
          'udieresis': 0xFC, 'yacute': 0xFD, 'ydieresis': 0xFF}


def all_skeletons():
    g = {}
    g.update(upper())
    g.update(lower())
    g.update(digits())
    g.update(punct())
    g['dotlessi'] = G(0, L((0, 0), (0, XH)))
    g['dotlessj'] = G(200, chain([(200, XH), (200, -60)], arc(60, -60, 140, 150, 0, -150)))
    for name, (base, kind) in ACCENTED.items():
        strokes, w = g[base]
        top = (CAP if base[0].isupper() else XH) + 50
        g[name] = (strokes + mark(kind, w / 2, top), w)
    EXT_CMAP.clear()
    ext, cm = extended(g)
    g.update(ext)
    EXT_CMAP.update(cm)
    return g


EXT_CMAP = {}


# ---------- rasterise + trace ----------
def outline(strokes, sw):
    pts = [p for st in strokes for p in st]
    if not pts:
        return []
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = sw
    x0, y0 = min(xs) - pad, min(ys) - pad
    W = int((max(xs) - x0 + pad) * S) + 4
    H = int((max(ys) - y0 + pad) * S) + 4
    img = np.zeros((H, W), np.uint8)
    r = int(round(sw * S / 2))
    tp = lambda p: (int(round((p[0] - x0) * S)), int(round(H - (p[1] - y0) * S)))
    for st in strokes:
        q = [tp(p) for p in st]
        for a, b in zip(q, q[1:]):
            cv2.line(img, a, b, 255, thickness=2 * r, lineType=cv2.LINE_8)
        for p in q:
            cv2.circle(img, p, r if len(q) > 1 else int(r * 1.2), 255, -1, lineType=cv2.LINE_8)
    contours, hier = cv2.findContours(img, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in contours:
        c = cv2.approxPolyDP(c, 1.1, True)
        if len(c) < 3:
            continue
        poly = [((pt[0][0]) / S + x0, (H - pt[0][1]) / S + y0) for pt in c]
        out.append(poly)
    # orientation: TrueType wants outer contours clockwise; holes counter-clockwise.
    fixed = []
    for poly in out:
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2
        inside = sum(1 for other in out if other is not poly and contains(other, poly[0]))
        outer = inside % 2 == 0
        if (outer and area > 0) or (not outer and area < 0):
            poly = poly[::-1]
        fixed.append(poly)
    return fixed


def contains(poly, pt):
    x, y = pt
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1:
            c = not c
    return c


def build(path, family, style, sw, side):
    skel = all_skeletons()
    names = ['.notdef'] + sorted(skel.keys())
    cmap = {}
    for n in skel:
        if len(n) == 1:
            cmap[ord(n)] = n
        elif n in UNI:
            cmap[UNI[n]] = n
        elif n in LATIN1:
            cmap[LATIN1[n]] = n
    cmap[0xA0] = 'space'
    cmap.update(EXT_CMAP)
    glyphs, metrics = {}, {}
    pen = TTGlyphPen(None)
    pen.moveTo((60, 0)); pen.lineTo((60, CAP)); pen.lineTo((440, CAP)); pen.lineTo((440, 0)); pen.closePath()
    pen.moveTo((120, 60)); pen.lineTo((380, 60)); pen.lineTo((380, CAP - 60)); pen.lineTo((120, CAP - 60)); pen.closePath()
    glyphs['.notdef'] = pen.glyph(); metrics['.notdef'] = (500, 60)
    for n, (strokes, w) in skel.items():
        shift = side + sw / 2
        moved = [[(x + shift, y) for x, y in st] for st in strokes]
        polys = outline(moved, sw)
        pen = TTGlyphPen(None)
        for poly in polys:
            pen.moveTo(tuple(map(round, poly[0])))
            for p in poly[1:]:
                pen.lineTo(tuple(map(round, p)))
            pen.closePath()
        gl = pen.glyph()
        adv = int(round(w + sw + 2 * side))
        glyphs[n] = gl
        gl.recalcBounds(None)
        metrics[n] = (adv, getattr(gl, 'xMin', 0) if polys else 0)
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=900, descent=-260)
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-260, sTypoLineGap=0, usWinAscent=960, usWinDescent=300,
                sxHeight=XH, sCapHeight=CAP, usWeightClass=700 if style == 'Bold' else 400,
                fsSelection=0x20 if style == 'Bold' else 0x40)
    fb.setupNameTable({'familyName': family, 'styleName': style,
                       'uniqueFontIdentifier': f'{family} {style} 1.0', 'fullName': f'{family} {style}',
                       'psName': f'{family.replace(" ", "")}-{style}', 'version': 'Version 1.000',
                       'licenseDescription': 'CC0 1.0 Universal (public domain dedication). Original design drawn for the Indigo Cube ES-DE theme.'})
    fb.setupPost()
    fb.setupHead(unitsPerEm=UPM, macStyle=1 if style == 'Bold' else 0)
    fb.save(path)


if __name__ == '__main__':
    out = sys.argv[1]
    build(f'{out}/IndigoCube.ttf', 'Indigo Cube Sans', 'Regular', sw=84, side=62)
    build(f'{out}/IndigoCubeBold.ttf', 'Indigo Cube Sans', 'Bold', sw=124, side=58)
    print('ok')
