import os, json
import numpy as np
from PIL import Image, ImageFont, ImageDraw
SRC = '/home/claude/pp_src2/pocketpop-es-de/assets/sysinfo'
FONT = ImageFont.truetype('/home/claude/pp_src2/pocketpop-es-de/assets/fonts/PocketPopBold.ttf', 12)
P = 34.2857 * 100 / 1200  # pixel pitch in the image
CH = [chr(c) for c in range(33, 127)] + list('—–éèü·×½')
GLY = {}
for c in CH:
    adv = FONT.getlength(c)
    if adv <= 0: continue
    im = Image.new('L', (int(adv) + 4, 16), 0)
    ImageDraw.Draw(im).text((0, 12), c, font=FONT, fill=255, anchor='ls')
    b = (np.array(im) > 127)
    GLY[c] = (b[:, :int(round(adv))], int(round(adv)))

def grid(a, x0, ytop):
    # native rows: baseline row index 12 in glyph bitmaps => cap top at row 5 (700 units tall)
    rows, cols = 16, int((1140 - x0) / P)
    g = np.zeros((rows, cols), bool)
    for r in range(rows):
        y = ytop + (r - 5 + 0.5) * P
        if not (0 <= y < a.shape[0]): continue
        for c in range(cols):
            x = x0 + (c + 0.5) * P
            if x < a.shape[1]: g[r, c] = a[int(y), int(x)] > 127
    return g

def decode(g, maxcols):
    s, x = '', 0
    while x < maxcols:
        if not g[:, x:x + 3].any():
            if not g[:, x:maxcols].any(): break
            s += ' '; x += 3; continue
        best = None
        for c, (b, adv) in GLY.items():
            w = b.shape[1]
            if x + w > g.shape[1]: continue
            region = g[:, x:x + w]
            if (region == b).all() and (best is None or b.sum() > best[2]):
                best = (c, adv, b.sum())
        if best is None:
            s += '?'; x += 1; continue
        s += best[0]; x += best[1]
    return s.replace('  ', ' ').strip()


def sample(a, x, ytop, w):
    g = np.zeros((16, w), bool)
    for r in range(16):
        y = ytop + (r - 5 + 0.5) * P
        if not (0 <= y < a.shape[0]): continue
        for c in range(w):
            xx = x + (c + 0.5) * P
            if xx < a.shape[1]: g[r, c] = a[int(y), int(xx)] > 127
    return g

def decode_raw(a, xstart, xend, ytop):
    band = a[int(ytop - 6 * P):int(ytop + 11 * P), :] > 127
    lit = band.any(0)
    s, x = '', xstart
    while True:
        nxt = np.nonzero(lit[int(x):xend])[0]
        if len(nxt) == 0: break
        gap = nxt[0]
        if s and gap > 1.6 * P: s += ' '
        x = int(x) + nxt[0]
        best = None
        for c, (b, adv) in GLY.items():
            w = b.shape[1]
            # glyph bitmap may start with blank columns (left bearing); align its first lit column
            cols = np.nonzero(b.any(0))[0]
            if len(cols) == 0: continue
            lb = cols[0]
            reg = sample(a, x - lb * P, ytop, w)
            if (reg == b).all() and (best is None or b.sum() > best[2]):
                best = (c, adv, b.sum(), lb)
        if best is None:
            s += '?'; x += P; continue
        s += best[0]
        x = x - best[3] * P + (best[1] - 1) * P + P * 0.5
    return s.strip()

def find(a, y0, y1, x0, x1):
    c = a[y0:y1, x0:x1] > 127
    ys, xs = np.nonzero(c)
    return (None, None) if len(xs) == 0 else (x0 + xs.min(), y0 + ys.min())

out = {}
for fn in sorted(os.listdir(SRC)):
    a = np.array(Image.open(f'{SRC}/{fn}').convert('RGBA'))[..., 3]
    row = {}
    for k, (x0, x1, y0, y1) in {'maker': (30, 590, 64, 108), 'year': (30, 590, 146, 192), 'type': (590, 1140, 64, 108), 'media': (590, 1140, 146, 192)}.items():
        xs, ys = find(a, y0, y1, x0, x1)
        if xs is None: row[k] = ''; continue
        # cap top: the first lit row could be a lowercase-only word; use the known baselines instead
        ytop = 75 if k in ('maker', 'type') else 157
        xstart = 40 if x0 == 30 else 600
        row[k] = decode_raw(a, xstart, x1, ytop)
    out[fn[:-4]] = row
json.dump(out, open('/home/claude/indigo_build/facts/facts.json', 'w'), indent=1, ensure_ascii=False)
bad = {k: v for k, v in out.items() if any('?' in x for x in v.values())}
print(len(out), 'with ?:', len(bad))
for k in list(bad)[:10]: print(k, bad[k])
