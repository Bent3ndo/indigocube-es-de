"""Per-system glass game cases for box art (List + Cover layouts).

Every case is drawn on the same square canvas: a clear, iridescent-rimmed plastic case with a hinge spine on the left,
whose window is shaped like that system's box art (keep case, jewel case, cardboard box...). Two files per system:
  art/cases/back/<system>.webp   smoked glass behind the cover (shows as the empty part of the case)
  art/cases/<system>.webp        the case rim, spine and a faint sleeve reflection, drawn over the cover
The theme scales the cover into the window (see gen_theme.py), so covers of the expected shape fill it exactly.
"""
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else \
    '/home/claude/indigo_build/theme2/indigocube-es-de'
CS, RIM, SPINE = 800, 22, 30          # canvas size, rim width, hinge spine width (shared with gen_theme.py)

DVD, BLURAY, JEWEL, CARTON = 0.70, 0.80, 1.0, 0.72
# typical box-art shape (width / height) by ES-DE system name; PAL/European boxes where regions differ
ASPECT = {
    'gc': DVD, 'wii': DVD, 'ps2': DVD, 'xbox': DVD, 'xbox360': DVD, 'wiiu': 0.71, 'primehack': DVD,
    'ps3': BLURAY, 'ps4': BLURAY, 'ps5': BLURAY, 'xboxone': BLURAY, 'xboxseries': BLURAY,
    'switch': 0.62, 'psp': 0.58, 'psvita': 0.78, 'nds': 0.88, 'n3ds': 0.87,
    'psx': JEWEL, 'dreamcast': JEWEL, 'segacd': JEWEL, 'megacd': JEWEL, 'megacdjp': JEWEL, 'saturn': JEWEL,
    'saturnjp': JEWEL, 'pcenginecd': JEWEL, 'tg-cd': JEWEL, 'neogeocd': JEWEL, 'neogeocdjp': JEWEL, 'cdimono1': JEWEL,
    'pcfx': JEWEL, '3do': JEWEL, 'amigacd32': JEWEL, 'cdtv': JEWEL, 'atarijaguarcd': JEWEL, 'pcengine': JEWEL,
    'n64': 1.38, 'snesna': 1.39, 'famicom': 1.45, 'sfc': 1.5,
    'gb': 1.0, 'gbc': 1.0, 'gba': 1.0, 'virtualboy': 0.8, 'pokemini': 1.0,
    'ngp': 0.8, 'ngpc': 0.8, 'wonderswan': 0.8, 'wonderswancolor': 0.8,
    'tg16': 0.75, 'steam': 0.67, 'epic': 0.75, 'windows': 0.78, 'windows9x': 0.78, 'windows3x': 0.78, 'dos': 0.78,
    'pc': 0.78,
}


def aspect_of(system):
    return ASPECT.get(system, CARTON)


def rmask(box, rad):
    mk = Image.new('L', (CS, CS), 0)
    ImageDraw.Draw(mk).rounded_rectangle(box, rad, fill=255)
    return np.array(mk).astype(np.float32) / 255


def window(a):
    """Window box (x0, y0, x1, y1) inside the canvas for box art of shape a."""
    aw, ah = CS - 2 * RIM - SPINE, CS - 2 * RIM
    wh = min(ah, aw / a)
    ww = wh * a
    fw, fh = ww + 2 * RIM + SPINE, wh + 2 * RIM
    x0, y0 = (CS - fw) / 2, (CS - fh) / 2
    return (x0, y0, x0 + fw, y0 + fh), (x0 + RIM + SPINE, y0 + RIM, x0 + RIM + SPINE + ww, y0 + RIM + wh)


def case(a):
    (ox0, oy0, ox1, oy1), (ix0, iy0, ix1, iy1) = window(a)
    outer = rmask([ox0, oy0, ox1 - 1, oy1 - 1], 18)
    inner = rmask([ix0, iy0, ix1 - 1, iy1 - 1], 4)
    yy, xx = np.mgrid[0:CS, 0:CS].astype(np.float32)
    u, v = (xx - ox0) / (ox1 - ox0), (yy - oy0) / (oy1 - oy0)
    t = (np.arctan2(v - 0.5, u - 0.5) + math.pi) / (2 * math.pi)
    irid = np.stack([0.66 + 0.28 * np.sin(2 * math.pi * t),
                     0.76 + 0.2 * np.sin(2 * math.pi * (t + 0.33)),
                     0.88 + 0.12 * np.sin(2 * math.pi * (t + 0.66))], -1)
    light = np.clip(1.2 - (u + v) * 0.4, 0.62, 1.12)[..., None]
    rgb = np.clip(irid * light, 0, 1)
    ring = outer * (1 - inner)
    alpha = ring * 0.72
    img = Image.fromarray(np.dstack([rgb * 255, alpha * 255]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(img)
    # hinge spine with ribs
    sx0, sx1 = ox0 + 6, ix0 - 6
    d.rounded_rectangle([sx0, oy0 + 8, sx1, oy1 - 9], 6, fill=(30, 30, 60, 120))
    for y in np.arange(oy0 + 26, oy1 - 26, 16):
        d.line([(sx0 + 4, y), (sx1 - 4, y)], fill=(230, 240, 255, 70), width=2)
    # edges: bright outer edge, dark inner lip, soft secondary line
    d.rounded_rectangle([ox0 + 1, oy0 + 1, ox1 - 2, oy1 - 2], 17, outline=(240, 250, 255, 200), width=3)
    d.rounded_rectangle([ix0 - 2, iy0 - 2, ix1 + 1, iy1 + 1], 5, outline=(12, 14, 34, 200), width=3)
    d.rounded_rectangle([ix0 - 7, iy0 - 7, ix1 + 6, iy1 + 6], 8, outline=(225, 245, 255, 70), width=2)
    # the clear sleeve over the cover: a diagonal reflection band and a soft top sheen
    sheen = Image.new('L', (CS, CS), 0)
    sd = ImageDraw.Draw(sheen)
    w, h = ix1 - ix0, iy1 - iy0
    sd.polygon([(ix0 + w * 0.08, iy0), (ix0 + w * 0.42, iy0), (ix0 + w * 0.05, iy1), (ix0 - w * 0.29, iy1)], fill=34)
    sd.polygon([(ix0 + w * 0.5, iy0), (ix0 + w * 0.6, iy0), (ix0 + w * 0.23, iy1), (ix0 + w * 0.13, iy1)], fill=20)
    sd.rectangle([ix0, iy0, ix1, iy0 + h * 0.06], fill=26)
    sheen = sheen.filter(ImageFilter.GaussianBlur(6))
    clip = Image.fromarray((inner * 255).astype(np.uint8))
    sheen = Image.fromarray(np.minimum(np.array(sheen), np.array(clip)))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (CS, CS), 255)] * 3 + [sheen]))
    arr = np.array(img)
    arr[arr[..., 3] == 0] = 0
    back = Image.new('RGBA', (CS, CS), (0, 0, 0, 0))
    ImageDraw.Draw(back).rounded_rectangle([ix0 - 4, iy0 - 4, ix1 + 3, iy1 + 3], 6, fill=(16, 14, 40, 150))
    return Image.fromarray(arr, 'RGBA'), back


if __name__ == '__main__':
    if '--shapes' in sys.argv:
        for s_ in sorted({f.rsplit('.', 1)[0] for f in os.listdir(f'{ROOT}/art/icons')} | set(ASPECT)):
            print(s_, round(aspect_of(s_), 4))
        sys.exit()
    out = f'{ROOT}/art/cases'
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(f'{out}/back', exist_ok=True)
    systems = sorted({f.rsplit('.', 1)[0] for f in os.listdir(f'{ROOT}/art/icons')} | set(ASPECT) | {'default'})
    cache = {}
    for s in systems:
        a = round(aspect_of(s), 4)
        if a not in cache:
            fr, bk = case(a)
            p, q = f'/tmp/_case_{a}.webp', f'/tmp/_caseback_{a}.webp'
            fr.save(p, 'WEBP', lossless=True, method=6)
            bk.save(q, 'WEBP', lossless=True, method=6)
            cache[a] = (p, q)
        shutil.copyfile(cache[a][0], f'{out}/{s}.webp')
        shutil.copyfile(cache[a][1], f'{out}/back/{s}.webp')
    print('cases', len(systems), 'shapes', len(cache))
