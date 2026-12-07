"""Extra Indigo Cube assets for the extended layouts:
  - assets/schemes/<id>/screen.png   glass bevel frame with a see-through 4:3 window (video / screenshot)
  - assets/schemes/<id>/ledpanel.png dark LED read-out panel with a faint dot grid
  - assets/sysinfo/<system>.png       console facts (maker, year, type, media), drawn in the Indigo Cube fonts,
                                      white so the theme can tint them with the scheme's LED colour
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from schemes import SCHEMES, ORDER  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else '/home/claude/indigo_build/theme2/indigocube-es-de'
FONTS = f'{ROOT}/assets/fonts'
FACTS = os.path.join(os.path.dirname(__file__), '..', 'facts', 'facts.json')

# screen frame geometry (shared with gen_theme.py)
SCR_W, SCR_H, SCR_B = 1154, 900, 70          # window = 1014 x 760 (4:3)


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rmask(W, H, inset, rad):
    mk = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mk).rounded_rectangle([inset, inset, W - 1 - inset, H - 1 - inset], rad, fill=255)
    return np.array(mk).astype(np.float32) / 255


def screen(s, out, W=SCR_W, H=SCR_H, b=SCR_B, name='screen'):
    """Iridescent glass bevel like the cube panel, with a clear window for media to show through."""
    m = 6
    r = 40
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    outer = rmask(W, H, m, r)
    inner = rmask(W, H, b, 14)
    ang = np.arctan2(v - 0.5, u - 0.5)
    t = (ang + math.pi) / (2 * math.pi)
    irid = np.stack([0.35 + 0.35 * np.sin(2 * math.pi * t),
                     0.55 + 0.3 * np.sin(2 * math.pi * (t + 0.33)),
                     0.7 + 0.3 * np.sin(2 * math.pi * (t + 0.66))], -1)
    tint = np.array(rgb(s['glass'][1])) / 255
    irid = irid * 0.55 + tint * 0.45
    light = np.clip(1.25 - (u + v) * 0.6, 0.45, 1.2)[..., None]
    col = np.clip(irid * light, 0, 1)
    a = outer * (1 - inner) * 0.96
    img = Image.fromarray(np.dstack([col * 255, a * 255]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m + 2, m + 2, W - 3 - m, H - 3 - m], r, outline=(230, 255, 250, 160), width=3)
    d.rounded_rectangle([b - 2, b - 2, W - 1 - b + 2, H - 1 - b + 2], 16, outline=(10, 20, 40, 200), width=4)
    d.rounded_rectangle([b - 8, b - 8, W - 1 - b + 8, H - 1 - b + 8], 20, outline=(200, 255, 240, 70), width=2)
    for (x0, y0), (x1, y1) in [((m + 14, m + 14), (b - 6, b - 6)), ((W - m - 14, m + 14), (W - b + 6, b - 6)),
                               ((m + 14, H - m - 14), (b - 6, H - b + 6)), ((W - m - 14, H - m - 14), (W - b + 6, H - b + 6))]:
        d.line([(x0, y0), (x1, y1)], fill=(220, 255, 245, 130), width=3)
    sheen = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sheen).rounded_rectangle([m + 10, m + 8, W - m - 10, b - 14], 14, fill=95)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [sheen.filter(ImageFilter.GaussianBlur(6))]))
    img.save(f'{out}/{name}.png')


def ledpanel(s, out, W=1400, H=380):
    """Black LCD read-out with a faint dot grid and a thin glass rim in the scheme colour."""
    led = rgb(s['led'])
    rim = rgb(s['rim'][1])
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, W - 5, H - 5], 26, fill=(6, 5, 16, 225))
    dots = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    for y in range(22, H - 18, 11):
        for x in range(22, W - 18, 11):
            dd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=led + (26,))
    mask = Image.fromarray((rmask(W, H, 12, 20) * 255).astype(np.uint8))
    dots.putalpha(Image.fromarray(np.minimum(np.array(dots.getchannel('A')), np.array(mask))))
    img.alpha_composite(dots)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, W - 5, H - 5], 26, outline=rim + (255,), width=5)
    d.rounded_rectangle([11, 11, W - 12, H - 12], 20, outline=(255, 255, 255, 40), width=2)
    sheen = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sheen).rounded_rectangle([16, 14, W - 16, 60], 18, fill=36)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [sheen.filter(ImageFilter.GaussianBlur(8))]))
    img.save(f'{out}/ledpanel.png')


# facts image geometry (shared with gen_theme.py): drawn to sit inside the LED panel
FACT_W, FACT_H = 1240, 260


def fit_font(path, text, maxw, size):
    while size > 12:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= maxw:
            return f
        size -= 2
    return ImageFont.truetype(path, size)


def facts(out, only=None):
    os.makedirs(out, exist_ok=True)
    data = json.load(open(FACTS))
    if only:
        data = {k: v for k, v in data.items() if k in only}
    sans = ImageFont.truetype(f'{FONTS}/IndigoCube.ttf', 30)
    cols = [(0, 'maker', 'year'), (650, 'type', 'media')]
    colw = 590
    for sysname, row in data.items():
        img = Image.new('RGBA', (FACT_W, FACT_H), (255, 255, 255, 0))
        d = ImageDraw.Draw(img)
        for x, k1, k2 in cols:
            for y, k in ((0, k1), (138, k2)):
                # the label (Maker, Year, ...) is theme text so it can be translated; only the value is drawn here
                val = row[k] if row[k] not in ('-', '') else '—'
                f = fit_font(f'{FONTS}/IndigoCubeDots.ttf', val.upper(), colw, 62)
                d.text((x, y + 104), val.upper(), font=f, fill=(255, 255, 255, 255), anchor='ls')
        img.save(f'{out}/{sysname}.webp', 'WEBP', lossless=True, method=6)
    return len(data)


# ---------------------------------------------------------------- Details layout assets
def bevel_frame(s, out, name, W, H, b, r=30):
    """Iridescent glass bevel (like the cube) around a clear window of any shape."""
    m = 5
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    outer = rmask(W, H, m, r)
    inner = rmask(W, H, b, max(8, r - b // 2))
    ang = np.arctan2((v - 0.5) * H / W, u - 0.5)
    t = (ang + math.pi) / (2 * math.pi)
    irid = np.stack([0.35 + 0.35 * np.sin(2 * math.pi * t),
                     0.55 + 0.3 * np.sin(2 * math.pi * (t + 0.33)),
                     0.7 + 0.3 * np.sin(2 * math.pi * (t + 0.66))], -1)
    tint = np.array(rgb(s['glass'][1])) / 255
    irid = irid * 0.55 + tint * 0.45
    light = np.clip(1.25 - (u + v) * 0.6, 0.45, 1.2)[..., None]
    col = np.clip(irid * light, 0, 1)
    a = outer * (1 - inner) * 0.96
    img = Image.fromarray(np.dstack([col * 255, a * 255]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([m + 2, m + 2, W - 3 - m, H - 3 - m], r, outline=(230, 255, 250, 160), width=3)
    ri = max(8, r - b // 2)
    d.rounded_rectangle([b - 2, b - 2, W - 1 - b + 2, H - 1 - b + 2], ri, outline=(10, 20, 40, 200), width=3)
    sheen = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sheen).rounded_rectangle([m + 8, m + 6, W - m - 8, max(m + 12, b - 8)], 10, fill=95)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [sheen.filter(ImageFilter.GaussianBlur(5))]))
    img.save(f'{out}/{name}.png')


def box(s, out, W=1200, H=480):
    """Dark smoked-glass box with a thin rim in the scheme colour (blurb and marquee backing)."""
    rim = rgb(s['rim'][1]); lite = rgb(s['glass'][0])
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    g = np.linspace(0, 1, H)[:, None]
    top = np.array(rgb(s['glass'][2])) * 0.35 + 10
    fill = np.clip(top * (1 - g[..., None] * 0.5), 0, 255).repeat(W, 1)
    base = Image.fromarray(np.dstack([fill, np.full((H, W), 200)]).astype(np.uint8), 'RGBA')
    mask = Image.fromarray((rmask(W, H, 4, 28) * 255).astype(np.uint8))
    img.paste(base, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, W - 5, H - 5], 28, outline=rim + (255,), width=5)
    d.rounded_rectangle([11, 11, W - 12, H - 12], 22, outline=lite + (60,), width=2)
    sheen = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sheen).rounded_rectangle([16, 14, W - 16, 46], 14, fill=40)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [sheen.filter(ImageFilter.GaussianBlur(6))]))
    img.save(f'{out}/box.png')


def chip_icons(out, S=96):
    """White chip icons (tinted by the theme): calendar, clock, game pad."""
    os.makedirs(out, exist_ok=True)
    w = (255, 255, 255, 255)
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 18, 86, 86], 10, outline=w, width=8)
    d.rectangle([10, 18, 86, 38], fill=w)
    for x in (30, 66):
        d.rounded_rectangle([x - 5, 8, x + 5, 28], 4, fill=w)
    for yy in (50, 68):
        for xx in (28, 48, 68):
            d.rectangle([xx - 5, yy - 5, xx + 5, yy + 5], fill=w)
    im.save(f'{out}/calendar.png')
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    d.ellipse([8, 8, 88, 88], outline=w, width=8)
    d.line([(48, 48), (48, 24)], fill=w, width=8); d.line([(48, 48), (66, 58)], fill=w, width=8)
    d.ellipse([42, 42, 54, 54], fill=w)
    im.save(f'{out}/clock.png')
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 26, 92, 74], 24, fill=w)
    k = (0, 0, 0, 0)
    d.rectangle([18, 46, 38, 54], fill=k); d.rectangle([24, 40, 32, 60], fill=k)
    d.ellipse([60, 38, 70, 48], fill=k); d.ellipse([72, 50, 82, 60], fill=k)
    im.save(f'{out}/pad.png')
    # genre: a price-tag style label
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    d.polygon([(10, 18), (50, 18), (88, 52), (54, 88), (10, 50)], fill=w)
    d.ellipse([22, 28, 36, 42], fill=(0, 0, 0, 0))
    im.save(f'{out}/genre.png')
    # players: two heads and shoulders
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    d.ellipse([52, 14, 78, 40], fill=w); d.rounded_rectangle([42, 46, 90, 86], 18, fill=w)
    d.ellipse([16, 20, 42, 46], fill=w); d.rounded_rectangle([6, 52, 54, 90], 18, fill=w)
    d.rounded_rectangle([6, 52, 54, 90], 18, outline=(0, 0, 0, 0), width=4)
    im.save(f'{out}/players.png')


# screen frames for several window shapes; media is cropped to fill the window, so the frame always fits it
SCREEN_ASPECTS = {'43': 4 / 3, '32': 3 / 2, '1610': 16 / 10, '169': 16 / 9}


def details_assets(root):
    for sid in ORDER:
        o = f'{root}/assets/schemes/{sid}'
        for k, a in SCREEN_ASPECTS.items():
            ih = SCR_H - 2 * SCR_B
            screen(SCHEMES[sid], o, W=int(round(ih * a)) + 2 * SCR_B, H=SCR_H, b=SCR_B, name=f'screen_{k}')
        bevel_frame(SCHEMES[sid], o, 'mframe', 1400, 340, 30)
        box(SCHEMES[sid], o)
    chip_icons(f'{root}/assets/icons')


if __name__ == '__main__':
    for sid in ORDER:
        o = f'{ROOT}/assets/schemes/{sid}'
        screen(SCHEMES[sid], o)
        ledpanel(SCHEMES[sid], o)
    if '--facts' in sys.argv:
        print('facts', facts(f'{ROOT}/assets/sysinfo'))
        sys.exit()
    if '--details' not in sys.argv:
        print('facts', facts(f'{ROOT}/assets/sysinfo'))
    details_assets(ROOT)
    print('details assets ok')
