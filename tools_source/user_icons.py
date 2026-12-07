"""Prepare the icons supplied by the theme author: remove white or baked-checkerboard backgrounds, trim, and save as
512x512 PNGs under Indigo Cube's system names."""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

UP = '/mnt/user-data/uploads'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/indigo_build/theme2/indigocube-es-de/art/icons'

# source file, background kind, output names
JOBS = [
    ('3b357b54-image.webp', 'white', ['default']),
    ('16a00441-image.png', 'alpha', ['gp32']),
    ('3cf3c319-image.jpg', 'white', ['nuon']),
    ('c7b62250-image.png', 'alpha', ['pico']),
    ('14ec3744-image.png', 'white', ['playdia']),
    ('b45a5ada-image.jpg', 'white', ['vc4000']),
    ('e44aceb3-image.jpg', 'checker', ['mario', 'custom-mario']),
    ('88b42a93-image.jpg', 'checker', ['zelda', 'custom-zelda']),
    ('d8f87080-image.jpg', 'checker', ['pokemon', 'custom-pokemon']),
    ('b0a5522e-image.jpg', 'checker', ['metroid', 'custom-metroid']),
    ('e0624fd8-image.jpg', 'checker', ['auto-allgames']),
    ('c103e837-image.jpg', 'checker', ['auto-favorites']),
    ('72e05f86-image.png', 'circle+', ['primehack']),
    ('c1e091d6-image.png', 'circle', ['portmaster']),
    ('4a1e9dfb-image.jpg', 'checker', ['androidapps']),
    ('65a988f7-image.jpg', 'checker', ['androidgames']),
]


def fit_circle(nonwhite, skip=()):
    """Least-squares circle through the outermost non-white pixel along each ray from the centre."""
    H, W = nonwhite.shape
    ys, xs = np.nonzero(nonwhite)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    pts = []
    for deg in range(0, 360, 2):
        if any(lo <= deg <= hi for lo, hi in skip):
            continue
        t = np.radians(deg)
        for rr in np.arange(max(H, W) * 0.75, 0, -0.5):
            x, y = int(round(cx + rr * np.cos(t))), int(round(cy + rr * np.sin(t)))
            if 0 <= x < W and 0 <= y < H and nonwhite[y, x]:
                pts.append((x + 0.5, y + 0.5)); break
    P = np.array(pts)
    A = np.c_[2 * P, np.ones(len(P))]
    b = (P ** 2).sum(1)
    (x0, y0, c), *_ = np.linalg.lstsq(A, b, rcond=None)
    rad = np.sqrt(c + x0 ** 2 + y0 ** 2)
    res = np.abs(np.hypot(P[:, 0] - x0, P[:, 1] - y0) - rad)
    keep = res < np.median(res) * 3 + 0.5          # refit without outliers (blade tips, notches)
    (x0, y0, c), *_ = np.linalg.lstsq(A[keep], b[keep], rcond=None)
    return x0, y0, np.sqrt(c + x0 ** 2 + y0 ** 2)


def circle_logo(im, skip=(), extras=False, inset=1.3):
    """Round badge logos on white: a smooth, supersampled circle mask (the source edge is jagged), plus, when
    extras=True, the parts that stick out past the circle (PrimeHack's blade), cut out with colour-to-alpha."""
    a = np.array(im.convert('RGB')).astype(np.float32)
    H, W, _ = a.shape
    nonwhite = (255 - a).max(-1) > 18
    x0, y0, rad = fit_circle(nonwhite, skip)
    S = 4
    mk = Image.new('L', (W * S, H * S), 0)
    from PIL import ImageDraw
    rr = (rad - inset) * S
    ImageDraw.Draw(mk).ellipse([x0 * S - rr, y0 * S - rr, x0 * S + rr, y0 * S + rr], fill=255)
    alpha = np.array(mk.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    rgb = a.copy()
    if extras:
        # Parts outside the circle (the blade tips) have white highlight edges that melt into the backdrop, so each tip
        # is masked by the smooth convex outline of its pixels (a blade tip is convex) instead of a colour cut.
        import cv2
        yy, xx = np.mgrid[0:H, 0:W]
        outside = np.hypot(xx + 0.5 - x0, yy + 0.5 - y0) > rad + 2          # the tips only, not the ring's edge
        lab, n = ndimage.label(nonwhite & outside)
        hulls = Image.new('L', (W * S, H * S), 0)
        dr = ImageDraw.Draw(hulls)
        for i in range(1, n + 1):
            pts = np.argwhere(lab == i)
            if len(pts) < 30:
                continue
            xy = pts[:, ::-1].astype(np.float32)
            v = xy - np.array([x0, y0], np.float32)
            inward = xy - v / np.linalg.norm(v, axis=1, keepdims=True) * 10    # carry the tip's base into the circle
            hull = cv2.convexHull(np.vstack([xy, inward]))[:, 0]
            dr.polygon([((x + 0.5) * S, (y + 0.5) * S) for x, y in hull], fill=255)
        ha = np.array(hulls.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
        alpha = np.maximum(alpha, ha)
    return Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA')


def white_bg(im, tol):
    a = np.array(im.convert('RGB')).astype(np.float32)
    H, W, _ = a.shape
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, 0)
    d = np.sqrt(((a - bg) ** 2).sum(-1))
    near = d < tol
    lab, _ = ndimage.label(near)
    ids = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(ids))
    # enclosed gaps showing the backdrop (e.g. inside a cable loop): large, backdrop-coloured regions
    enc = near & ~bgm
    l3, n3 = ndimage.label(enc)
    if n3:
        sz = ndimage.sum(enc, l3, range(1, n3 + 1))
        bgm |= np.isin(l3, [i + 1 for i, v in enumerate(sz) if v >= H * W * 0.002])
    fg = ~bgm
    # keep the main object (drop specks)
    l2, n2 = ndimage.label(fg)
    if n2 > 1:
        sz = ndimage.sum(fg, l2, range(1, n2 + 1))
        fg = np.isin(l2, [i + 1 for i, v in enumerate(sz) if v >= sz.max() * 0.01])
    # Soft, clean edges: pixels in a thin band next to the background are anti-aliased blends of the object and the
    # white backdrop, so "un-mix" the white out of them (colour-to-alpha) instead of cutting them hard or blurring.
    band = fg & ndimage.binary_dilation(~fg, iterations=max(2, round(W / 400)))
    bgc = bg.astype(np.float32)
    al = np.max(np.abs(a - bgc) / np.maximum(np.where(a >= bgc, 255 - bgc, bgc), 1), axis=-1)
    al = np.clip(al, 0, 1)
    alpha = np.where(fg, 1.0, 0.0)
    alpha[band] = al[band]
    rgb = a.copy()
    m = band & (alpha > 0.01)
    rgb[m] = bgc + (a[m] - bgc) / alpha[m][:, None]
    rgb = np.clip(rgb, 0, 255)
    rgb[alpha <= 0.01] = 0
    out = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA')
    return out


_TEMPLATE = {}


def checker_bg(im):
    """All the cartridge pictures share one cartridge template; its silhouette is taken from the cleanest render
    (the Mario cartridge) and applied to every one of them."""
    if 'mask' not in _TEMPLATE:
        _TEMPLATE['mask'] = checker_mask(Image.open(f'{UP}/e44aceb3-image.jpg'))
    out = im.convert('RGBA')
    out.putalpha(_TEMPLATE['mask'])
    return out


def checker_mask(im):
    """Cartridge on a baked grey/white checkerboard: keep the dark plastic silhouette (and everything it encloses)."""
    a = np.array(im.convert('RGB')).astype(np.float32)
    L = a.mean(-1)
    dark = L < 165
    dark = ndimage.binary_closing(dark, iterations=4)
    lab, n = ndimage.label(dark)
    sz = ndimage.sum(dark, lab, range(1, n + 1))
    body = lab == (int(np.argmax(sz)) + 1)
    body = ndimage.binary_fill_holes(body)
    body = ndimage.binary_opening(body, iterations=3)
    body = ndimage.binary_erosion(body, iterations=1)
    return Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))


def finish(img):
    bb = img.getchannel('A').point(lambda v: 255 if v > 12 else 0).getbbox()
    img = img.crop(bb)
    s = max(img.size)
    sq = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    sq.alpha_composite(img, ((s - img.width) // 2, (s - img.height) // 2))
    return sq.resize((512, 512), Image.LANCZOS)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    for src, kind, names in JOBS:
        if only and not set(names) & set(only):
            continue
        im = Image.open(f'{UP}/{src}')
        if kind == 'alpha':
            img = im.convert('RGBA')
        elif kind == 'circle':
            img = circle_logo(im)
        elif kind == 'circle+':
            img = circle_logo(im, skip=((15, 75), (195, 255)), extras=True)
        elif kind == 'white':
            img = white_bg(im, 8 if 'webp' in src else 14)
        else:
            img = checker_bg(im)
        img = finish(img)
        for n in names:
            img.save(f'{OUT}/{n}.webp', 'WEBP', quality=90, method=6)
        print(src, '->', ', '.join(names))
