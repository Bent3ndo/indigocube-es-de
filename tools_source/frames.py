"""Per-system screen frames.

Every frame is drawn on the same 1.9:1 canvas, with a window shaped like that system's screenshots, centred, and the
dark screen already filled in. The theme draws the frame at a fixed size and the screenshot or video on top of it with
maxSize set to the window area, so ES-DE scales the media exactly as the window was drawn: matching media fills the
window with no cropping and no bars. The frames are neutral glass; the theme tints them with the colour scheme.
"""
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/home/claude/indigo_build/theme2/indigocube-es-de'
CW, CH, B = 1140, 600, 46          # canvas and bevel (shared with gen_theme.py)

# typical screenshot shape (width / height) as scraped, by ES-DE system name; anything else is 4:3
ASPECT = {
    'nes': 256 / 240, 'famicom': 256 / 240, 'fds': 256 / 240, 'pcfx': 256 / 240,
    'snes': 8 / 7, 'snesna': 8 / 7, 'sfc': 8 / 7, 'sneshd': 8 / 7, 'satellaview': 8 / 7, 'sufami': 8 / 7, 'sgb': 8 / 7,
    'pcengine': 8 / 7, 'pcenginecd': 8 / 7, 'tg16': 8 / 7, 'tg-cd': 8 / 7, 'supergrafx': 8 / 7,
    'megadrive': 10 / 7, 'megadrivejp': 10 / 7, 'genesis': 10 / 7, 'segacd': 10 / 7, 'megacd': 10 / 7, 'megacdjp': 10 / 7,
    'sega32x': 10 / 7, 'sega32xjp': 10 / 7, 'sega32xna': 10 / 7, 'neogeo': 10 / 7, 'neogeocd': 10 / 7, 'neogeocdjp': 10 / 7,
    'saturn': 10 / 7, 'saturnjp': 10 / 7, 'pico': 10 / 7,
    'gb': 10 / 9, 'gbc': 10 / 9, 'gamegear': 10 / 9, 'megaduck': 10 / 9,
    'gba': 3 / 2, 'pokemini': 3 / 2,
    'ngp': 160 / 152, 'ngpc': 160 / 152, 'gamate': 160 / 152, 'supervision': 1.0, 'pico8': 1.0, 'wasm4': 1.0,
    'wonderswan': 14 / 9, 'wonderswancolor': 14 / 9, 'atarilynx': 160 / 102, 'lynx': 160 / 102,
    'virtualboy': 384 / 224, 'arduboy': 2.0, 'tic80': 240 / 136, 'lowresnx': 1.25,
    'nds': 256 / 384, 'n3ds': 5 / 3, 'vectrex': 3 / 4,
    'psp': 480 / 272, 'psvita': 960 / 544,
    'wii': 16 / 9, 'primehack': 16 / 9, 'switch': 16 / 9, 'wiiu': 16 / 9, 'ps3': 16 / 9, 'ps4': 16 / 9, 'xbox360': 16 / 9, 'xboxone': 16 / 9, 'vircon32': 16 / 9,
    'steam': 16 / 9, 'windows': 16 / 9, 'android': 16 / 9, 'androidgames': 16 / 9, 'androidapps': 16 / 9,
}


def aspect_of(system):
    """Screen shape for a system. Collections (all games, favourites, custom ones) mix systems, and the default covers
    systems not listed, so they get the widest common shape: every screenshot then fits inside the window."""
    if system in ASPECT:
        return ASPECT[system]
    if system == 'default' or system.startswith(('auto-', 'custom-')):
        return 16 / 9
    return 4 / 3


def rmask(W, H, box, rad):
    mk = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mk).rounded_rectangle(box, rad, fill=255)
    return np.array(mk).astype(np.float32) / 255


def frame(a):
    wh = min(CH - 2 * B, (CW - 2 * B) / a)
    ww = wh * a
    fw, fh = ww + 2 * B, wh + 2 * B
    x0, y0 = (CW - fw) / 2, (CH - fh) / 2
    ox = [x0 + 3, y0 + 3, x0 + fw - 4, y0 + fh - 4]
    ix = [x0 + B, y0 + B, x0 + B + ww - 1, y0 + B + wh - 1]
    outer, inner = rmask(CW, CH, ox, 26), rmask(CW, CH, ix, 6)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
    u, v = (xx - x0) / fw, (yy - y0) / fh
    t = (np.arctan2((v - 0.5) * fh / fw, u - 0.5) + math.pi) / (2 * math.pi)
    irid = np.stack([0.62 + 0.3 * np.sin(2 * math.pi * t),
                     0.74 + 0.22 * np.sin(2 * math.pi * (t + 0.33)),
                     0.86 + 0.14 * np.sin(2 * math.pi * (t + 0.66))], -1)
    light = np.clip(1.22 - (u + v) * 0.45, 0.6, 1.15)[..., None]
    col = np.clip(irid * light, 0, 1)
    ring = outer * (1 - inner)
    a_ = ring * 0.96
    img = Image.fromarray(np.dstack([col * 255, a_ * 255]).astype(np.uint8), 'RGBA')
    # the dark screen behind the media, drawn separately underneath it
    back = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
    ImageDraw.Draw(back).rounded_rectangle([ix[0] - 6, ix[1] - 6, ix[2] + 6, ix[3] + 6], 10, fill=(5, 4, 12, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([ox[0] + 2, ox[1] + 2, ox[2] - 2, ox[3] - 2], 24, outline=(235, 255, 250, 170), width=3)
    d.rounded_rectangle([ix[0] - 3, ix[1] - 3, ix[2] + 3, ix[3] + 3], 8, outline=(10, 20, 40, 220), width=4)
    d.rounded_rectangle([ix[0] - 8, ix[1] - 8, ix[2] + 8, ix[3] + 8], 12, outline=(220, 255, 245, 80), width=2)
    for (p, q) in [((ox[0] + 9, ox[1] + 9), (ix[0] - 4, ix[1] - 4)), ((ox[2] - 9, ox[1] + 9), (ix[2] + 4, ix[1] - 4)),
                   ((ox[0] + 9, ox[3] - 9), (ix[0] - 4, ix[3] + 4)), ((ox[2] - 9, ox[3] - 9), (ix[2] + 4, ix[3] + 4))]:
        d.line([p, q], fill=(230, 255, 248, 140), width=3)
    sheen = Image.new('L', (CW, CH), 0)
    ImageDraw.Draw(sheen).rounded_rectangle([ox[0] + 8, ox[1] + 6, ox[2] - 8, ix[1] - 10], 10, fill=100)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (CW, CH), 255)] * 3 + [sheen.filter(ImageFilter.GaussianBlur(4))]))
    arr = np.array(img)
    arr[arr[..., 3] == 0] = 0                       # clean transparent pixels so the PNG compresses well
    return Image.fromarray(arr, 'RGBA'), back


if __name__ == '__main__':
    if '--shapes' in sys.argv:          # print system -> shape, for gen_theme.py
        for s_ in sorted({f.rsplit('.', 1)[0] for f in os.listdir(f'{ROOT}/art/icons')} | set(ASPECT)):
            print(s_, round(aspect_of(s_), 4))
        sys.exit()
    out = f'{ROOT}/art/frames'
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(f'{out}/back', exist_ok=True)
    systems = sorted({f.rsplit('.', 1)[0] for f in os.listdir(f'{ROOT}/art/icons')} | set(ASPECT) | {'default'})
    cache = {}
    for s in systems:
        a = round(aspect_of(s), 4)
        if a not in cache:
            fr, bk = frame(a)
            p, q = f'/tmp/_frame_{a}.png', f'/tmp/_back_{a}.png'
            fr.save(p, optimize=True); bk.save(q, optimize=True)
            cache[a] = (p, q)
        shutil.copyfile(cache[a][0], f'{out}/{s}.png')
        shutil.copyfile(cache[a][1], f'{out}/back/{s}.png')
    print('frames', len(systems), 'shapes', len(cache))
