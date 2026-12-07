"""Generate Indigo Cube theme assets for every colour scheme."""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from schemes import SCHEMES, ORDER  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/indigo_build/theme2/indigocube-es-de'
FONT_B = f'{ROOT}/assets/fonts/IndigoCubeBold.ttf'


def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def svg_png(svg, out, w, h=None):
    tmp = f'/tmp/_a_{os.getpid()}.svg'
    open(tmp, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h or w), tmp, '-o', out], check=True)


# ---------------------------------------------------------------- glass memory-card tile
def glass_svg(gl, gm, gd, rl, rd, fill_a=(0.78, 0.5, 0.72), bright=False):
    shine = 0.55 if bright else 0.42
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="352" height="352" viewBox="0 0 352 352"><defs>
 <linearGradient id="f" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{gl}" stop-opacity="{fill_a[0]}"/>
  <stop offset="0.42" stop-color="{gm}" stop-opacity="{fill_a[1]}"/><stop offset="1" stop-color="{gd}" stop-opacity="{fill_a[2]}"/></linearGradient>
 <radialGradient id="w" cx="0.5" cy="0.52" r="0.62"><stop offset="0.5" stop-color="{gd}" stop-opacity="0.2"/><stop offset="1" stop-color="{gd}" stop-opacity="0"/></radialGradient>
 <linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop offset="0.7" stop-color="#000010" stop-opacity="0"/><stop offset="1" stop-color="#000010" stop-opacity="0.35"/></linearGradient>
 <linearGradient id="s" x1="0" y1="0" x2="1" y2="0.6"><stop offset="0" stop-color="#fff" stop-opacity="{shine}"/><stop offset="0.55" stop-color="#fff" stop-opacity="0.1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
 <linearGradient id="r" x1="0" y1="0" x2="0.6" y2="1"><stop offset="0" stop-color="{rl}"/><stop offset="1" stop-color="{rd}"/></linearGradient>
 <linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.6"/><stop offset="0.45" stop-color="#fff" stop-opacity="0.12"/>
  <stop offset="0.6" stop-color="#000" stop-opacity="0.12"/><stop offset="1" stop-color="#000" stop-opacity="0.5"/></linearGradient>
 <filter id="d" x="-20%" y="-20%" width="140%" height="150%"><feGaussianBlur in="SourceAlpha" stdDeviation="7"/><feOffset dx="4" dy="9"/>
  <feComponentTransfer><feFuncA type="linear" slope="0.6"/></feComponentTransfer></filter>
 <clipPath id="c"><rect x="26" y="22" width="300" height="300" rx="46"/></clipPath></defs>
 <rect x="26" y="22" width="300" height="300" rx="46" fill="#000" filter="url(#d)"/>
 <rect x="26" y="22" width="300" height="300" rx="46" fill="url(#f)"/>
 <g clip-path="url(#c)"><rect x="26" y="22" width="300" height="300" fill="url(#w)"/><rect x="26" y="22" width="300" height="300" fill="url(#l)"/>
  <path d="M26,22 H326 V70 C250,150 120,120 26,210 Z" fill="url(#s)"/>
  <path d="M26,232 C110,170 230,190 326,110 V128 C230,206 110,190 26,250 Z" fill="#fff" opacity="0.07"/></g>
 <rect x="34" y="30" width="284" height="284" rx="39" fill="none" stroke="url(#b)" stroke-width="8"/>
 <rect x="27.5" y="23.5" width="297" height="297" rx="45" fill="none" stroke="url(#r)" stroke-width="3.5"/>
 <path d="M60,27 H292" stroke="#fff" stroke-opacity="0.7" stroke-width="2" stroke-linecap="round"/></svg>'''


def tiles(sid, s, out):
    gl, gm, gd = s['glass']
    svg_png(glass_svg(gl, gm, gd, *s['rim']), f'{out}/tile.png', 256)
    # selected: the pale lifted cube from the memory-card screen, faintly tinted by the scheme
    mix = lambda a, b, t: '#%02x%02x%02x' % tuple(int(x + (y - x) * t) for x, y in zip(rgb(a), rgb(b)))
    svg_png(glass_svg(mix(gl, '#ffffff', 0.7), mix(gm, '#dff4ff', 0.75), mix(gd, '#a8d8ff', 0.6), '#ffffff', mix(gm, '#ffffff', 0.4),
                      fill_a=(0.95, 0.9, 0.95), bright=True), f'{out}/tile_sel.png', 256)


# ---------------------------------------------------------------- iridescent glass cube panel
def cube(sid, s, out, W=900):
    S = W
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    m = int(S * 0.04)            # outer margin
    bev = int(S * 0.075)         # bevel depth
    r = int(S * 0.06)
    # outer and inner masks
    def rmask(inset, rad):
        mk = Image.new('L', (S, S), 0)
        ImageDraw.Draw(mk).rounded_rectangle([inset, inset, S - 1 - inset, S - 1 - inset], rad, fill=255)
        return np.array(mk).astype(np.float32) / 255
    outer, inner = rmask(m, r), rmask(m + bev, max(4, r - bev // 2))
    # iridescent bevel: hue sweeps around the frame (teal -> green -> blue -> violet), lit from top-left
    ang = np.arctan2(yy - 0.5, xx - 0.5)
    t = (ang + math.pi) / (2 * math.pi)
    irid = np.stack([0.35 + 0.35 * np.sin(2 * math.pi * (t + 0.0)),
                     0.55 + 0.3 * np.sin(2 * math.pi * (t + 0.33)),
                     0.7 + 0.3 * np.sin(2 * math.pi * (t + 0.66))], -1)
    tint = np.array(rgb(s['glass'][1])) / 255
    irid = irid * 0.6 + tint * 0.4
    light = np.clip(1.25 - (xx + yy) * 0.6, 0.45, 1.2)[..., None]
    bevel_rgb = np.clip(irid * light, 0, 1)
    # inner glass: teal-green top fading to the scheme's deep colour at the bottom, dark centre
    top = np.array([0.18, 0.42, 0.36]) * 0.6 + tint * 0.25
    bot = np.array(rgb(s['glass'][2])) / 255 * 0.55
    v = yy[..., None]
    inner_rgb = top * (1 - v) + bot * v
    centre = np.exp(-(((xx - 0.5) ** 2 + (yy - 0.55) ** 2) / 0.08))[..., None]
    inner_rgb = inner_rgb * (1 - 0.45 * centre)
    rgbm = np.where(inner[..., None] > 0.5, inner_rgb, bevel_rgb)
    a = outer * np.where(inner > 0.5, 0.82, 0.95)
    arr = np.dstack([np.clip(rgbm, 0, 1) * 255, a * 255]).astype(np.uint8)
    img = Image.fromarray(arr, 'RGBA')
    d = ImageDraw.Draw(img)
    # facet lines: inner edge, outer edge highlight, corner diagonals
    i0, i1 = m + bev, S - 1 - m - bev
    d.rounded_rectangle([m + 2, m + 2, S - 3 - m, S - 3 - m], r, outline=(230, 255, 250, 150), width=max(2, S // 300))
    d.rounded_rectangle([i0, i0, i1, i1], max(4, r - bev // 2), outline=(10, 20, 40, 170), width=max(2, S // 260))
    d.rounded_rectangle([i0 + 4, i0 + 4, i1 - 4, i1 - 4], max(4, r - bev // 2), outline=(200, 255, 240, 70), width=max(1, S // 450))
    for (x0, y0), (x1, y1) in [((m + r // 3, m + r // 3), (i0 + 6, i0 + 6)), ((S - m - r // 3, m + r // 3), (i1 - 6, i0 + 6)),
                               ((m + r // 3, S - m - r // 3), (i0 + 6, i1 - 6)), ((S - m - r // 3, S - m - r // 3), (i1 - 6, i1 - 6))]:
        d.line([(x0, y0), (x1, y1)], fill=(220, 255, 245, 120), width=max(2, S // 300))
    # top sheen across the bevel
    sheen = Image.new('L', (S, S), 0)
    ImageDraw.Draw(sheen).rounded_rectangle([m + 6, m + 6, S - m - 6, m + bev - 6], r // 2, fill=90)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (S, S), 255)] * 3 + [sheen.filter(ImageFilter.GaussianBlur(S // 120))]))
    img.save(f'{out}/cube.png')


# ---------------------------------------------------------------- info bar, chips, LED, list highlight
def infobar(sid, s, out, W=1600, H=240):
    a, b = np.array(rgb(s['bar'][0])), np.array(rgb(s['bar'][1]))
    t = np.linspace(0, 1, W)[None, :, None]
    g = (a * (1 - t) + b * t).repeat(H, 0)
    v = np.linspace(0, 1, H)[:, None, None]
    g = g * (1.12 - 0.25 * v)                       # lit from the top
    img = Image.fromarray(np.clip(np.dstack([g, np.full((H, W), 255)]), 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(img)
    hl = Image.new('L', (W, H), 0); ImageDraw.Draw(hl).rectangle([8, 8, W - 9, 26], fill=60)
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [hl.filter(ImageFilter.GaussianBlur(6))]))
    d.rectangle([0, 0, W - 1, H - 1], outline=(240, 238, 255, 255), width=7)
    img.save(f'{out}/infobar.png')
    # tall panel for the cube/details text (same look, portrait)
    img.resize((900, 600)).save(f'{out}/panel.png')


def chip(out):
    W, H = 400, 100
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, W - 3, H - 3], fill=(10, 6, 40, 110), outline=(245, 245, 255, 255), width=6)
    img.save(f'{out}/chip.png')


def led(sid, s, out):
    c = rgb(s['led'])
    S = 64
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([7, 7, S - 8, S - 8], fill=c + (255,))
    d.rectangle([7, 7, S - 8, 16], fill=tuple(min(255, int(x * 1.25 + 30)) for x in c) + (255,))
    d.rectangle([7, S - 16, S - 8, S - 8], fill=tuple(int(x * 0.7) for x in c) + (255,))
    img.save(f'{out}/led.png')
    # soft glow strip that sits behind the LED column
    g = Image.new('RGBA', (64, 64), c + (0,))
    ga = Image.new('L', (64, 64), 0); ImageDraw.Draw(ga).rectangle([16, 0, 48, 63], fill=110)
    g.putalpha(ga.filter(ImageFilter.GaussianBlur(10)))
    g.save(f'{out}/led_glow.png')


# ---------------------------------------------------------------- shared: background grid, vignette, white
def shared(out):
    S = 64
    cell = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(cell)
    d.line([(0, 0), (S, 0)], fill=(255, 255, 255, 255), width=2)
    d.line([(0, 0), (0, S)], fill=(255, 255, 255, 255), width=2)
    cell.save(f'{out}/grid_cell.png')
    W, H = 1280, 720
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - W / 2) / (W * 0.5)) ** 2 + ((yy - H * 0.46) / (H * 0.55)) ** 2)
    a = np.clip((dist - 0.35) / 0.75, 0, 1) ** 1.4
    Image.fromarray(np.dstack([np.zeros((H, W, 3)), a * 255]).astype(np.uint8), 'RGBA').save(f'{out}/vignette.png')
    Image.new('RGBA', (8, 8), (255, 255, 255, 255)).save(f'{out}/white.png')
    # default artwork when a game has none: a dim empty memory-card slot
    no = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    ImageDraw.Draw(no).rounded_rectangle([56, 56, 200, 200], 24, fill=(40, 30, 140, 150))
    no.filter(ImageFilter.GaussianBlur(3)).save(f'{out}/noart.png')


# ---------------------------------------------------------------- help-button icons (glowing letters, like the console)
def glow_letter(ch, col, out, font=FONT_B, size=128):
    S = size
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    F = ImageFont.truetype(font, int(S * 0.78))
    lay = Image.new('L', (S, S), 0)
    ImageDraw.Draw(lay).text((S / 2, S / 2 + S * 0.02), ch, font=F, fill=255, anchor='mm')
    halo = Image.new('RGBA', (S, S), rgb(col) + (0,)); halo.putalpha(lay.filter(ImageFilter.GaussianBlur(S * 0.1)).point(lambda v: min(255, v * 2)))
    img.alpha_composite(halo)
    core = Image.new('RGBA', (S, S), tuple(min(255, int(x * 0.35 + 170)) for x in rgb(col)) + (0,)); core.putalpha(lay)
    img.alpha_composite(core)
    img.save(out)


def stick_icon(out, S=128):
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, r in enumerate([0.46, 0.36, 0.26, 0.16]):
        g = 210 - i * 25
        d.ellipse([S / 2 - r * S, S / 2 - r * S, S / 2 + r * S, S / 2 + r * S], outline=(g, g, g + 10, 255), width=max(3, S // 26))
    d.ellipse([S * 0.42, S * 0.42, S * 0.58, S * 0.58], fill=(220, 220, 232, 255))
    img.save(out)


def pill_icon(text, out, S=128):
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, S * 0.3, S - 5, S * 0.7], S * 0.2, fill=(150, 148, 176, 255))
    F = ImageFont.truetype(FONT_B, int(S * 0.22))
    d.text((S / 2, S / 2), text, font=F, fill=(20, 16, 48, 255), anchor='mm')
    img.save(out)


def help_icons(out):
    os.makedirs(out, exist_ok=True)
    letters = {'a': ('A', '#2ad890'), 'b': ('B', '#ff3a8a'), 'x': ('X', '#c8c8d8'), 'y': ('Y', '#c8c8d8')}
    # ES-DE needs a separate file for every button entry
    for pad in ['XBOX', 'PS', 'switch', 'SNES']:
        for k, (ch, col) in letters.items():
            glow_letter(ch, col, f'{out}/button_{k}_{pad}.png')
    for k in ['dpad_updown', 'dpad_leftright', 'dpad_all', 'thumbstick_click']:
        stick_icon(f'{out}/{k}.png')
    for k, t in [('button_l', 'L'), ('button_r', 'R'), ('button_lr', 'L R'), ('button_lt', 'LT'), ('button_rt', 'RT'), ('button_ltrt', 'LT RT')]:
        pill_icon(t, f'{out}/{k}.png')
    for k in ['start_XBOX', 'start_XBOX360', 'start_PS123', 'start_PS4', 'start_PS5', 'start_switch', 'start_SNES']:
        pill_icon('START', f'{out}/button_{k}.png')
    for k in ['back_XBOX', 'back_XBOX360', 'back_PS123', 'back_PS4', 'back_PS5', 'back_switch', 'back_SNES']:
        pill_icon('SELECT', f'{out}/button_{k}.png')


# ---------------------------------------------------------------- sounds: soft glassy chimes
def sounds(out, sr=44100):
    import wave
    os.makedirs(out, exist_ok=True)

    def tone(freqs, dur, decay, vol=0.35, bell=True, delay=0.0):
        t = np.arange(int(sr * (dur + delay))) / sr
        sig = np.zeros_like(t)
        for i, f in enumerate(freqs):
            start = delay * i
            tt = np.clip(t - start, 0, None)
            env = np.where(t >= start, np.exp(-tt * decay) * (1 - np.exp(-tt * 400)), 0)
            s_ = np.sin(2 * np.pi * f * tt)
            if bell:
                s_ += 0.35 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * decay * 2) + 0.2 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * decay * 3)
            sig += s_ * env
        sig = sig / max(1e-6, np.abs(sig).max()) * vol
        return sig

    def save(name, sig):
        # small stereo room: slightly delayed copy on the right
        d = int(sr * 0.012)
        left = sig; right = np.concatenate([np.zeros(d), sig[:-d]]) * 0.9
        data = (np.stack([left, right], -1) * 32767).astype(np.int16)
        with wave.open(f'{out}/{name}.wav', 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(data.tobytes())

    save('scroll', tone([1318.5], 0.09, 45, 0.22))
    save('systembrowse', tone([987.8, 1318.5], 0.18, 22, 0.3, delay=0.035))
    save('quicksysselect', tone([1174.7, 1568.0], 0.2, 20, 0.3, delay=0.03))
    save('select', tone([880.0, 1318.5, 1760.0], 0.32, 12, 0.34, delay=0.045))
    save('back', tone([1318.5, 880.0], 0.24, 16, 0.3, delay=0.05))
    save('favorite', tone([1568.0, 2093.0, 2637.0], 0.38, 10, 0.3, delay=0.05))
    save('launch', tone([659.3, 987.8, 1318.5, 1975.5], 0.9, 4.5, 0.38, delay=0.07))


if __name__ == '__main__':
    for sid in ORDER:
        out = f'{ROOT}/assets/schemes/{sid}'
        os.makedirs(out, exist_ok=True)
        s = SCHEMES[sid]
        tiles(sid, s, out); cube(sid, s, out); infobar(sid, s, out); led(sid, s, out); chip(out)
    os.makedirs(f'{ROOT}/assets/shared', exist_ok=True)
    shared(f'{ROOT}/assets/shared')
    help_icons(f'{ROOT}/assets/help')
    sounds(f'{ROOT}/sounds')
    print('ok')
