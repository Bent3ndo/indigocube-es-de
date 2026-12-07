"""Cut the controller/console renders out of the NSO-style carousel icons (solid red backdrop, logo + year below).

Source: szymon-kulak/es-de-moderntheme-nsoicons (MIT), the default carousel icons of ES-DE's Modern theme
(CC BY-NC-SA 4.0). Changes made here: red background removed, logo/year text and rule removed, image trimmed
and resized.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

SRC = sys.argv[1]
OUT = sys.argv[2]
SIZE = 512
BG = np.array([231, 0, 18], np.float32)

SHADOWED = {'gc'}
HOLED = {'astrocade', 'easyrpg', 'naomi', 'naomi2', 'naomigd', 'scummvm', 'triforce', 'psp', 'psvita'}

ALIAS = {'androidapps': 'android', 'androidgames': 'android', 'astrocde': 'astrocade', 'atarixegs': 'atarixe',
         'lynx': 'atarilynx', 'cdi': 'cdimono1', 'c20': 'vic20', 'msdos': 'dos'}


def cutout(path, SHADOW=False, HOLES=False):
    im = np.array(Image.open(path).convert('RGB')).astype(np.float32)
    H, W, _ = im.shape
    d = np.sqrt(((im - BG) ** 2).sum(-1))
    # background: red-like pixels connected to the border
    near = d < 70
    lab, n = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # optional: also treat the darker, shadowed backdrop as background (only for renders that carry a red shadow)
    if SHADOW:
        shadow = (im[..., 0] > im[..., 1] + im[..., 2] + 70) & (im[..., 1] < 70) & (im[..., 2] < 80)
        lab3, _ = ndimage.label(shadow | bg)
        ids = set(np.unique(lab3[bg])) - {0}
        bg = np.isin(lab3, list(ids))
    # enclosed gaps showing the flat backdrop (cable loops, gaps between cabinet legs), for renders listed in HOLED
    if HOLES:
        flat = (d < 14) & ~bg
        l3, n3 = ndimage.label(flat)
        if n3:
            sz = ndimage.sum(flat, l3, range(1, n3 + 1))
            cys = ndimage.center_of_mass(flat, l3, range(1, n3 + 1))
            ys = np.nonzero((~bg).any(1))[0]
            top = ys[0] + 0.3 * (int(H * 0.75) - ys[0])
            holes = np.isin(l3, [i + 1 for i, v in enumerate(sz) if v >= 300 and cys[i][0] > top])
            bg |= ndimage.binary_dilation(holes, iterations=6) & near
    fg = ~bg
    # drop the logo / year / rule: keep the object above the widest empty band in the lower part
    rows = fg.any(1)
    top_obj = np.nonzero(rows)[0][0]
    cut = H
    y = int(H * 0.45)
    while y < H:
        if not rows[y]:
            y2 = y
            while y2 < H and not rows[y2]:
                y2 += 1
            if y2 - y >= 6:
                cut = y
                break
            y = y2
        y += 1
    fg[cut:] = False
    # remove small specks that are not part of the main object
    lab2, n2 = ndimage.label(fg)
    if n2 > 1:
        sizes = ndimage.sum(fg, lab2, range(1, n2 + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s >= max(60, sizes.max() * 0.004)]
        fg = np.isin(lab2, keep)
    # soft alpha at the edge: within 3px of the background use colour distance, inside fully opaque
    inside = ndimage.binary_erosion(fg, iterations=3)
    edge = fg & ~inside
    a = np.zeros((H, W), np.float32)
    a[inside] = 1
    soft = np.clip((d - 40) / 140, 0, 1)
    a[edge] = soft[edge]
    # small 1px blur on the edge for smoothness
    a = np.where(edge, ndimage.uniform_filter(a, 3), a)
    a[~fg] = 0
    # decontaminate: remove the red backdrop mixed into semi-transparent edge pixels
    aa = np.clip(a, 1e-3, 1)[..., None]
    col = np.where((a > 0)[..., None] & (a < 1)[..., None], (im - (1 - aa) * BG) / aa, im)
    # pixels still strongly red-shifted at the edge get desaturated toward their luminance
    lum = (col * [0.3, 0.59, 0.11]).sum(-1, keepdims=True)
    redshift = np.clip((col[..., 0] - (col[..., 1] + col[..., 2]) / 2 - 60) / 120, 0, 1)[..., None]
    col = np.where(edge[..., None], col * (1 - redshift) + lum * redshift, col)
    col = np.clip(col, 0, 255)
    rgba = np.dstack([col, a * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, 'RGBA')
    bb = img.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    img = img.crop(bb)
    # square canvas, object fitted with a small margin
    s = max(img.size)
    canvas = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    canvas.alpha_composite(img, ((s - img.width) // 2, (s - img.height) // 2))
    return canvas.resize((SIZE, SIZE), Image.LANCZOS)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[3].split(',') if len(sys.argv) > 3 else None
    srcs = {f[:-4] for f in os.listdir(SRC) if f.endswith('.jpg')}
    targets = names or sorted(srcs | set(ALIAS))
    done = 0
    for t in targets:
        s = ALIAS.get(t, t)
        if s not in srcs:
            continue
        cutout(f'{SRC}/{s}.jpg', SHADOW=s in SHADOWED, HOLES=s in HOLED).save(f'{OUT}/{t}.png', optimize=True)
        done += 1
    print('cut', done)
