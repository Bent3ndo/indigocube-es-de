"""Approximate ES-DE render of the generated layouts, straight from gen_theme's layout functions."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import gen_theme as G  # noqa: E402
from schemes import SCHEMES  # noqa: E402

T = '/home/claude/indigo_build/theme2/indigocube-es-de'
COLORS = {'fsSmall': 0.03, 'fsInfo': 0.027, 'fsHelp': 0.024, 'fsMid': 0.04, 'fsBig': 0.05, 'fsHuge': 0.065, 'fsDots': 0.06, 'fsDotsBig': 0.075,
          'fsList': 0.042, 'fsListS': 0.036, 'fsBlurb': 0.03,
          'fontMain': f'{T}/assets/fonts/IndigoCube.ttf', 'fontBold': f'{T}/assets/fonts/IndigoCubeBold.ttf',
          'fontDots': f'{T}/assets/fonts/IndigoCubeDots.ttf'}
SYSTEMS = ['snes', 'n64', 'gc', 'psx', 'megadrive', 'gba', 'dreamcast', 'nes', 'ps2', 'gb', 'saturn', 'n3ds', 'wii', 'xbox',
           'mastersystem', 'gbc', 'arcade', 'nds', 'pcengine', 'atari2600', 'amiga', 'c64', 'switch', 'psp']
GAMES = ['Barrel Bros.', 'Brick Storm', 'Dune Rider', 'Frost Quest Adventures', 'Ghost Ward', 'Hex Knights', 'Iron Harbor', 'Lucky Lanes',
         'Mecha Duel', 'Moon Fort', 'Neon Drift', 'Orbit Golf', 'Pixel Kart', 'Puzzle Pop', 'Rogue Comet', 'Sky Lancer']
SEL_GAME = 3
DESC = ('Guide two penguin siblings across a frozen archipelago, sliding, stacking and skating through forty stages. '
        'Team up in two-player mode to reach hidden igloos.')
GAME_META = {'name': 'Frost Quest', 'players': '1-2', 'releasedate': '1996', 'genre': 'Platformer', 'developer': 'Polar Works', 'lastplayed': 'never',
             'description': DESC}


def scheme_vars(sid):
    s = SCHEMES[sid]
    return {'schemeId': sid, 'ledColor': s['led'][1:], 'accentColor': s['accent'][1:], 'onBg': 'FFFFFF',
            'onBgSoft': s['soft'][1:], 'barText': 'FFFFFF', 'selectorColor': s['led'][1:] + 'E6', 'selectedText': '0E0A24',
            'gridColor': '9A9AB2' + ('60' if sid == 'pearlwhite' else '50'), 'frameTint': G.tint_of(s), 'gridImageType': 'cover', 'gridImageFit': 'cover'}


def sub(v, env):
    v = str(v)
    for k, val in env.items():
        v = v.replace('${' + k + '}', str(val))
    return v


def col(h):
    h = h.lstrip('#')
    if len(h) == 6:
        h += 'FF'
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4, 6))


def P(s):
    a, b = s.split()
    return float(a), float(b)


def tinted(im, c):
    if c[:3] == (255, 255, 255) and c[3] == 255:
        return im
    r, g, b, a = im.split()
    from PIL import ImageChops
    lay = Image.new('RGBA', im.size, c[:3] + (255,))
    out = ImageChops.multiply(im.convert('RGBA'), lay)
    out.putalpha(a.point(lambda v: v * c[3] // 255))
    return out


class R:
    def __init__(self, W, H, env, system, cover):
        self.W, self.H, self.env, self.system, self.cover = W, H, env, system, cover
        self.img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
        self.layers = []

    def box(self, p, size=None):
        x, y = P(p['pos']) if 'pos' in p else (0, 0)
        ox, oy = P(p.get('origin', '0 0'))
        w, h = P(size or p['size'])
        return x * self.W - ox * w * self.W, y * self.H - oy * h * self.H, w * self.W, h * self.H

    def font(self, p, key='fontSize', default='fsMid'):
        path = sub(p.get('fontPath', '${fontMain}'), self.env)
        return ImageFont.truetype(path, max(8, int(float(sub(p.get(key, '${' + default + '}'), self.env)) * self.H)))

    def load(self, path):
        path = sub(path, self.env).replace('${system.theme}', self.system)
        return Image.open(path.replace('./', T + '/', 1)).convert('RGBA')

    # ---- elements
    def image(self, p):
        if 'imageType' in p:
            t = p['imageType'].split(',')[0].strip()
            src = self.cover.get(t if t in self.cover else 'cover')
            if src is None:
                return
            im = src
        else:
            im = self.load(p['path'])
        c = col(sub(p.get('color', 'FFFFFFFF'), self.env))
        nearest = p.get('interpolation', 'nearest') == 'nearest'
        rs = Image.NEAREST if nearest else Image.LANCZOS
        if 'cropSize' in p or 'imageCropSize' in p:
            cw, ch = P(p.get('cropSize', p.get('imageCropSize'))); cw *= self.W; ch *= self.H
            k = max(cw / im.width, ch / im.height)
            im2 = im.resize((max(1, int(im.width * k + 0.5)), max(1, int(im.height * k + 0.5))), Image.LANCZOS)
            l = (im2.width - cw) / 2; t = (im2.height - ch) / 2
            im2 = im2.crop((int(l), int(t), int(l + cw), int(t + ch)))
            x, y = P(p['pos']); ox, oy = P(p.get('origin', '0 0'))
            self.img.alpha_composite(im2, (int(x * self.W - ox * cw), int(y * self.H - oy * ch)))
            return
        if 'maxSize' in p:
            mw, mh = P(p['maxSize']); mw *= self.W; mh *= self.H
            k = min(mw / im.width, mh / im.height)
            w, h = im.width * k, im.height * k
            x, y = P(p['pos']); ox, oy = P(p.get('origin', '0 0'))
            x0, y0 = x * self.W - ox * w, y * self.H - oy * h
            self.img.alpha_composite(tinted(im.resize((max(1, int(w)), max(1, int(h))), rs), c), (int(x0), int(y0)))
            return
        x0, y0, w, h = self.box(p)
        if p.get('tile') == 'true':
            tw, th = P(p['tileSize'])
            th = th * self.H
            tw = tw * self.W if tw else th * im.width / im.height
            cell = tinted(im.resize((max(1, round(tw)), max(1, round(th))), Image.LANCZOS), c)
            lay = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
            offx = (w % tw) / 2 if p.get('tileHorizontalAlignment') == 'center' else 0
            offy = (h % th) / 2 if p.get('tileVerticalAlignment') == 'center' else 0
            yy = -th + offy
            while yy < h:
                xx = -tw + offx
                while xx < w:
                    lay.alpha_composite(cell, (int(round(xx)), int(round(yy)))) if xx >= 0 and yy >= 0 else lay.paste(cell, (int(round(xx)), int(round(yy))), cell)
                    xx += tw
                yy += th
            self.img.alpha_composite(lay, (int(x0), int(y0)))
            return
        self.img.alpha_composite(tinted(im.resize((max(1, int(w)), max(1, int(h))), rs), c), (int(x0), int(y0)))

    def svgimg(self, path, h):
        import subprocess
        out = f'/tmp/_pv_{abs(hash((path, h)))}.png'
        if not os.path.exists(out):
            subprocess.run(['rsvg-convert', '-h', str(max(4, int(h))), path.replace('./', T + '/', 1), '-o', out], check=True)
        return Image.open(out).convert('RGBA')

    def rating(self, p, value=4):
        x, y = P(p['pos']); ox, oy = P(p.get('origin', '0 0'))
        h = P(p['size'])[1] * self.H
        on, off = self.svgimg(p['filledPath'], h), self.svgimg(p['unfilledPath'], h)
        c = col(sub(p.get('color', 'FFFFFFFF'), self.env))
        on, off = tinted(on, c), tinted(off, c)
        w = on.width * 5
        x0, y0 = x * self.W - ox * w, y * self.H - oy * h
        for i in range(5):
            self.img.alpha_composite(on if i < value else off, (int(x0 + i * on.width), int(y0)))

    def badges(self, p):
        x, y = P(p['pos']); ox, oy = P(p.get('origin', '0 0'))
        h = P(p['size'])[1] * self.H
        ims = [self.svgimg(p[f'customBadgeIcon:{b}'], h) for b in ('favorite', 'completed')]
        w = sum(i.width for i in ims) + h * 0.2
        x0 = x * self.W - ox * w if p.get('horizontalAlignment') == 'right' else x * self.W - ox * w
        for im in ims:
            self.img.alpha_composite(im, (int(x0), int(y * self.H - oy * h)))
            x0 += im.width + h * 0.2

    def text(self, p, value=None):
        if value is None:
            if 'text' in p:
                value = sub(p['text'], self.env).replace('${system.fullName}', self.sysname)
            elif 'systemdata' in p:
                value = {'gamecountGamesNoText': '36', 'gamecountGames': '36 games', 'gamecount': '36 games available'}[p['systemdata']]
            elif 'metadata' in p:
                value = GAME_META.get(p['metadata'], p.get('defaultValue', ''))
            else:
                value = ''
        if p.get('letterCase') == 'uppercase':
            value = value.upper()
        F = self.font(p)
        x0, y0, w, h = self.box(p)
        c = col(sub(p.get('color', 'FFFFFFFF'), self.env))
        d = ImageDraw.Draw(self.img)
        # word wrap into the box
        words, lines, cur = value.split(), [], ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if F.getlength(t) <= w or not cur:
                cur = t
            else:
                lines.append(cur); cur = wd
        if cur:
            lines.append(cur)
        lh = F.size * float(p.get('lineSpacing', 1.2))
        if p.get('container') != 'true' and p.get('metadata') != 'description' and p.get('verticalAlignment') != 'top':
            lines = lines[:max(1, int(h // lh))] if len(lines) * lh > h * 1.05 else lines
        total = len(lines) * lh
        va = p.get('verticalAlignment', 'top' if p.get('container') == 'true' else 'center')
        yy = y0 if va == 'top' else y0 + (h - total) / 2
        for ln in lines:
            if yy + lh > y0 + h + lh * 0.2 and p.get('container') == 'true':
                break
            lw = F.getlength(ln)
            ha = p.get('horizontalAlignment', 'left')
            xx = x0 if ha == 'left' else (x0 + (w - lw) / 2 if ha == 'center' else x0 + w - lw)
            d.text((xx, yy + (lh - F.size) / 2), ln, font=F, fill=c)
            yy += lh

    def grid(self, p, view):
        x0, y0, w, h = self.box(p)
        iw, ih = P(p['itemSize']); iw *= self.W; ih *= self.H
        sw, sh = P(p['itemSpacing']); sw *= self.W; sh *= self.H
        cols = max(1, int((w + sw) // (iw + sw)))
        rows = max(1, int((h + sh) // (ih + sh)))
        startx = x0 + (w - (cols * iw + (cols - 1) * sw)) / 2
        bg = self.load(p['backgroundImage']); sel = self.load(p['selectorImage'])
        items = SYSTEMS if view == 'system' else list(range(16))
        k = float(p.get('imageRelativeScale', 1))
        scale = float(p.get('itemScale', 1))
        selected = 2 if view == 'system' else SEL_GAME
        drawn = []
        for i in range(min(len(items), cols * rows)):
            cx = startx + (i % cols) * (iw + sw) + iw / 2
            cy = y0 + (i // cols) * (ih + sh) + ih / 2
            drawn.append((i, cx, cy))
        for i, cx, cy in sorted(drawn, key=lambda t: t[0] == selected):
            s = scale if i == selected else 1
            w2, h2 = iw * s, ih * s
            if i == selected and p.get('scaleInwards') == 'true':
                cx = min(max(cx, x0 + w2 / 2), x0 + w - w2 / 2)
            tile = Image.new('RGBA', (int(w2), int(h2)), (0, 0, 0, 0))
            tile.alpha_composite(bg.resize((int(w2), int(h2)), Image.LANCZOS))
            if i == selected:
                tile.alpha_composite(sel.resize((int(w2), int(h2)), Image.LANCZOS))
            if view == 'system':
                im = self.load(f'./art/icons/{items[i]}.webp')
                nearest = False
            else:
                im = self.covers[i % len(self.covers)]
                nearest = False
            kw, kh = w2 * k, h2 * k
            fit = sub(p.get('imageFit', 'contain'), self.env)
            if fit == 'cover':
                f_ = max(kw / im.width, kh / im.height)
                im2 = im.resize((max(1, int(im.width * f_)), max(1, int(im.height * f_))), Image.LANCZOS)
                l_ = (im2.width - kw) / 2; t_ = (im2.height - kh) / 2
                im2 = im2.crop((int(l_), int(t_), int(l_ + kw), int(t_ + kh)))
            else:
                f_ = min(kw / im.width, kh / im.height)
                im2 = im.resize((max(1, int(im.width * f_)), max(1, int(im.height * f_))), Image.NEAREST if nearest else Image.LANCZOS)
            tile.alpha_composite(im2, ((tile.width - im2.width) // 2, (tile.height - im2.height) // 2))
            if i != selected:
                a = tile.split()[3].point(lambda v: int(v * float(p.get('unfocusedItemOpacity', 1))))
                tile.putalpha(a)
            self.img.alpha_composite(tile, (int(cx - w2 / 2), int(cy - h2 / 2)))
        if view == 'system':
            self.system = items[selected]
            self.sysname = SYSNAMES.get(self.system, self.system)

    def carousel(self, p):
        x0, y0, w, h = self.box(p)
        iw, ih = P(p['itemSize']); iw *= self.W; ih *= self.H
        n = int(p.get('maxItemCount', 3))
        step = w / n
        cx, cy = x0 + w / 2, y0 + h / 2
        idx = 2
        for off in range(-(n // 2) - 1, n // 2 + 2):
            j = idx + off
            if j < 0 or j >= len(SYSTEMS):
                continue
            s = float(p.get('itemScale', 1)) if off == 0 else 1
            im = self.load(f'./art/icons/{SYSTEMS[j]}.webp')
            im.thumbnail((int(iw * s), int(ih * s)), Image.LANCZOS)
            if off:
                dim = float(p.get('unfocusedItemDimming', 1)); sat = float(p.get('unfocusedItemSaturation', 1))
                from PIL import ImageEnhance
                a_ = im.split()[3]
                im = ImageEnhance.Brightness(ImageEnhance.Color(im.convert('RGB')).enhance(sat)).enhance(dim).convert('RGBA')
                im.putalpha(a_.point(lambda v: int(v * float(p.get('unfocusedItemOpacity', 0.5)))))
            mg = P(p.get('selectedItemMargins', '0 0'))[0] * self.W
            x = cx + off * step + (mg if off > 0 else -mg if off < 0 else 0) - im.width / 2
            if -im.width < x < self.W:
                self.img.alpha_composite(im, (int(x), int(cy - im.height / 2)))
        self.system = SYSTEMS[idx]
        self.sysname = SYSNAMES.get(self.system, self.system)

    def textlist(self, p):
        x0, y0, w, h = self.box(p)
        F = self.font(p, 'fontSize', 'fsList')
        lh = F.size * float(p.get('lineSpacing', 1.5))
        sel_h = F.size * 1.5
        d = ImageDraw.Draw(self.img)
        n = int(h // lh)
        hm = float(p.get('horizontalMargin', 0)) * self.W
        ml, mr = P(p.get('selectedBackgroundMargins', '0 0')); ml *= self.W; mr *= self.W
        rad = min(float(p.get('selectedBackgroundCornerRadius', 0)) * self.W, sel_h / 2)
        sc = col(sub(p['selectedBackgroundColor'], self.env))
        clip = Image.new('RGBA', self.img.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(clip)
        for i, g in enumerate(GAMES[:n]):
            yy = y0 + i * lh
            maxw = w - 2 * hm
            while F.getlength(g) > maxw and len(g) > 1:
                g = g[:-1]
            tw = F.getlength(g)
            if i == SEL_GAME:
                dc.rounded_rectangle([x0 + hm - ml, yy + (lh - sel_h) / 2, x0 + hm + tw + mr, yy + (lh + sel_h) / 2], radius=rad, fill=sc)
                c = col(sub(p['selectedColor'], self.env))
            else:
                c = col(sub(p['primaryColor'], self.env))
            dc.text((x0 + hm, yy + (lh - F.size) / 2), g, font=F, fill=c)
        # ES-DE clips to [x0 + hm - ml, x0 + w - hm + mr]
        mask = Image.new('L', self.img.size, 0)
        ImageDraw.Draw(mask).rectangle([x0 + hm - ml, y0, x0 + w - hm + mr, y0 + h], fill=255)
        clip.putalpha(Image.fromarray(__import__('numpy').minimum(__import__('numpy').array(clip.getchannel('A')), __import__('numpy').array(mask))))
        self.img.alpha_composite(clip)

    def help(self, entries):
        narrow = self.W / self.H < 1.3
        fs = 0.021 if narrow else 0.024
        F = ImageFont.truetype(COLORS['fontMain'], int(fs * self.H))
        icons = {'dpad_all': 'dpad_all', 'a': 'button_a_XBOX', 'b': 'button_b_XBOX', 'x': 'button_x_XBOX', 'y': 'button_y_XBOX',
                 'start': 'button_start_XBOX', 'back': 'button_back_XBOX', 'ls': 'thumbstick_click', 'rs': 'thumbstick_click'}
        sz = int(fs * self.H * (1.0 if narrow else 1.05) * 1.1)
        items = []
        for key, label in entries:
            path = f'{T}/assets/help/{icons[key]}.png'
            if not os.path.exists(path):
                path = f'{T}/assets/help/dpad_all.png'
            ic = Image.open(path).convert('RGBA').resize((sz, sz), Image.LANCZOS)
            items.append((ic, label.capitalize()))
        sp, gap = (0.01 if narrow else 0.016) * self.W, (0.004 if narrow else 0.005) * self.W
        total = sum(sz + gap + F.getlength(l) for _, l in items) + sp * (len(items) - 1)
        x = self.W / 2 - total / 2
        y = 0.94 * self.H
        d = ImageDraw.Draw(self.img)
        for ic, l in items:
            self.img.alpha_composite(ic, (int(x), int(y - sz / 2)))
            x += sz + gap
            d.text((x, y - F.size / 2 - 1), l, font=F, fill=(255, 255, 255))
            x += F.getlength(l) + sp




SYSNAMES = {'n64': 'Nintendo 64', 'snes': 'Super Nintendo', 'gc': 'GameCube', 'psx': 'PlayStation'}


def make_cover(i):
    import colorsys
    W, H = 300, 420
    im = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    h = (i * 0.13) % 1
    a = tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h, 0.6, 0.9))
    b = tuple(int(c * 255) for c in colorsys.hsv_to_rgb((h + 0.1) % 1, 0.8, 0.45))
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a[k] * (1 - t) + b[k] * t) for k in range(3)) + (255,))
    d.rectangle([0, 0, W - 1, H - 1], outline=(255, 255, 255, 180), width=4)
    F = ImageFont.truetype(COLORS['fontBold'], 34)
    d.text((W / 2, H * 0.2), GAMES[i % len(GAMES)], font=F, anchor='mm', fill=(255, 255, 255))
    d.ellipse([W * 0.25, H * 0.4, W * 0.75, H * 0.4 + W * 0.5], fill=(255, 255, 255, 90))
    return im


def make_marquee():
    im = Image.new('RGBA', (900, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    F = ImageFont.truetype(COLORS['fontBold'], 96)
    for o in range(8, 0, -2):
        d.text((450 + o, 110 + o), 'FROST QUEST', font=F, anchor='mm', fill=(20, 40, 120, 255))
    d.text((450, 110), 'FROST QUEST', font=F, anchor='mm', fill=(160, 220, 255, 255))
    return im


def make_shot(a=16 / 9):
    H = 480
    W = int(H * a)
    im = Image.new('RGBA', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(60 + 120 * t), int(120 + 90 * t), int(230 - 40 * t), 255))
    d.polygon([(0, 360), (210, 250), (430, 330), (630, 230), (W, 320), (W, 480), (0, 480)], fill=(230, 245, 255, 255))
    d.rectangle([0, 420, W, H], fill=(90, 170, 230, 255))
    d.ellipse([280, 300, 340, 360], fill=(30, 30, 60, 255)); d.ellipse([292, 310, 328, 346], fill=(255, 255, 255, 255))
    F = ImageFont.truetype(COLORS['fontBold'], 30)
    d.text((20, 16), 'SCORE 004200', font=F, fill=(255, 255, 255, 255))
    return im


def make_mix(shot, cover, marquee):
    im = Image.new('RGBA', (1000, 800), (0, 0, 0, 0))
    im.alpha_composite(shot.resize((900, 675)), (100, 0))
    c = cover.resize((300, 420)); im.alpha_composite(c, (0, 380))
    m = marquee.resize((500, 122)); im.alpha_composite(m, (440, 650))
    return im


SHOT_A = None
LANG = 'en_US'


def render(variant, view, sid, aspect, H=720, system='n64', sysname='Nintendo 64'):
    r = dict(G.ASPECTS)[aspect]
    W = int(round(H * r))
    env = dict(COLORS); env.update(scheme_vars(sid))
    import languages as LG
    env.update({'lang' + k.capitalize(): v for k, v in zip(LG.KEYS, LG.T[LANG])})
    import frames as FR
    G.CUR['frame_a'] = FR.aspect_of(system)
    import cases as CA
    G.CUR['case_a'] = CA.aspect_of(system)
    shot, cov, mq = make_shot(SHOT_A or FR.aspect_of(system)), make_cover(SEL_GAME), make_marquee()
    cov = cov.resize((300, int(300 / G.CUR['case_a'])))
    rr = R(W, H, env, system, {'cover': cov, '3dbox': cov, 'marquee': mq, 'screenshot': shot, 'titlescreen': shot,
                              'miximage': make_mix(shot, cov, mq)})
    rr.sysname = sysname
    rr.covers = [make_cover(i) for i in range(16)]
    els = G.chrome(view, r) + G.layout(variant, r, view)
    if view == 'system' and not any(e[1] == 'topLabel' for e in els):
        els.insert(4, ('text', 'topLabel', dict(pos='0.5 0.07', origin='0.5 0.5', size='0.7 0.06', text='Choose a system.',
                                                horizontalAlignment='center', color='${onBg}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=40)))
    # primary element first so its selection sets the system for later elements
    prim = [e for e in els if e[0] in ('grid', 'carousel')]
    for e in prim:
        if e[0] == 'grid':
            pass
    if view == 'system':
        rr.system = 'n64' if not variant.startswith('memoryCard') else SYSTEMS[2]
        rr.sysname = SYSNAMES.get(rr.system, rr.system)
    for typ, name, p in sorted(els, key=lambda e: int(e[2].get('zIndex', 0))):
        if typ in ('image', 'video'):
            rr.image(p)
        elif typ == 'rating':
            rr.rating(p)
        elif typ == 'badges':
            rr.badges(p)
        elif typ in ('text', 'datetime', 'gamelistinfo'):
            if typ == 'gamelistinfo':
                rr.text(p, '16 games')
            else:
                rr.text(p)
        elif typ == 'grid':
            rr.grid(p, view)
        elif typ == 'carousel':
            rr.carousel(p)
        elif typ == 'textlist':
            rr.textlist(p)
        elif typ == 'clock':
            d = ImageDraw.Draw(rr.img)
            F = rr.font(p, 'fontSize', 'fsSmall')
            d.text((0.965 * W, 0.055 * H), '12:47', font=F, anchor='rm', fill=col(sub(p['color'], env)))
    if view == 'system':
        rr.help([('dpad_all', 'choose'), ('a', 'select'), ('start', 'menu')])
    else:
        rr.help([('back', 'options'), ('start', 'menu'), ('a', 'select'), ('b', 'back'), ('x', 'view media'),
                 ('y', 'favourites'), ('ls', 'system'), ('rs', 'random')])
    return rr.img.convert('RGB')


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    sch = ['indigo', 'jetblack', 'platinum', 'spice', 'pearlwhite', 'starlightgold']
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    for k, (v, *_) in enumerate(G.VARIANTS):
        if only and v not in only:
            continue
        for vw in ('system', 'gamelist'):
            render(v, vw, sch[k % 6], '16:9').save(f'{out}/{v}_{vw}.png')
    print('ok')
