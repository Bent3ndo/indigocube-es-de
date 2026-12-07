"""Rendered, GameCube-style rating stars and game badges (SVG, gradients only: no filters, so ES-DE draws them as-is).

Badges are small glass tiles, like the memory-card tiles, with a glossy white symbol. Stars are faceted gold
(filled) or smoked indigo glass (empty).
"""
import math
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/indigo_build/theme2/indigocube-es-de/assets'


def star_pts(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        r = ro if i % 2 == 0 else ri
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def poly(pts):
    return ' '.join(f'{x:.2f},{y:.2f}' for x, y in pts)


def star(filled):
    cx, cy = 32, 34
    pts = star_pts(cx, cy, 29, 13.5)
    if filled:
        defs = '''<radialGradient id="g" cx="0.42" cy="0.36" r="0.7">
  <stop offset="0" stop-color="#FFFBD8"/><stop offset="0.35" stop-color="#FFE45A"/>
  <stop offset="0.75" stop-color="#FFB21A"/><stop offset="1" stop-color="#D9780A"/></radialGradient>
 <linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.85"/>
  <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'''
        body = f'<polygon points="{poly(star_pts(cx + 1.2, cy + 2.2, 29, 13.5))}" fill="#1A0E40" fill-opacity="0.35"/>'
        body += f'<polygon points="{poly(pts)}" fill="url(#g)" stroke="#9A4E00" stroke-width="2.2" stroke-linejoin="round"/>'
        # facets: alternate darker wedges from the centre to the inner corners give a cut-gem / shine look
        for i in range(5):
            o = pts[2 * i]; a = pts[(2 * i + 1) % 10]
            body += f'<polygon points="{poly([(cx, cy), o, a])}" fill="#C86A00" fill-opacity="0.22"/>'
        body += f'<polygon points="{poly(star_pts(cx, cy - 3, 20, 9))}" fill="url(#h)" fill-opacity="0.55"/>'
        body += '<ellipse cx="24" cy="22" rx="5" ry="3" fill="#FFFFFF" fill-opacity="0.9" transform="rotate(-30 24 22)"/>'
    else:
        defs = '''<linearGradient id="g" x1="0" y1="0" x2="0.4" y2="1">
  <stop offset="0" stop-color="#B8B2F8" stop-opacity="0.55"/><stop offset="1" stop-color="#2A1F8A" stop-opacity="0.45"/></linearGradient>'''
        body = f'<polygon points="{poly(pts)}" fill="url(#g)" stroke="#D8D4FF" stroke-opacity="0.75" stroke-width="2" stroke-linejoin="round"/>'
        body += f'<polygon points="{poly(star_pts(cx, cy - 3, 18, 8))}" fill="#FFFFFF" fill-opacity="0.12"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><defs>{defs}</defs>{body}</svg>'


def glass_tile(c1, c2, c3, symbol):
    """64x64 mini glass tile: c1 light, c2 mid, c3 dark."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64"><defs>
 <linearGradient id="f" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="0.5" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/></linearGradient>
 <linearGradient id="s" x1="0" y1="0" x2="0.6" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.65"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
 <linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.9"/><stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.15"/><stop offset="1" stop-color="#000000" stop-opacity="0.35"/></linearGradient>
</defs>
 <rect x="5" y="7" width="56" height="56" rx="13" fill="#0A0620" fill-opacity="0.45"/>
 <rect x="3" y="3" width="56" height="56" rx="13" fill="url(#f)"/>
 <path d="M3,16 Q3,3 16,3 H46 Q59,3 59,16 V22 C44,32 22,24 3,36 Z" fill="url(#s)"/>
 <rect x="4.5" y="4.5" width="53" height="53" rx="11.5" fill="none" stroke="url(#b)" stroke-width="2.5"/>
 {symbol}
</svg>'''


def sym(path_d, extra=''):
    """White glossy symbol with a soft dark offset copy underneath."""
    return (f'<g transform="translate(1.2 1.8)" fill="#0A0630" fill-opacity="0.35">{path_d}</g>'
            f'<g fill="#FFFFFF">{path_d}</g>{extra}')


HEART = '<path d="M31,48 C20,40 13,33 13,25 C13,19 17.5,15 22.5,15 C26.5,15 29.5,17.5 31,20.5 C32.5,17.5 35.5,15 39.5,15 C44.5,15 49,19 49,25 C49,33 42,40 31,48 Z"/>'
CHECK = '<path d="M14,32 L19.5,26.5 L27,34 L42.5,18.5 L48,24 L27,45 Z"/>'
# kid game: a smiling face with a hair curl
KID = ('<circle cx="31" cy="33" r="14" fill="none" stroke="#FFFFFF" stroke-width="4.5"/>'
       '<circle cx="25.5" cy="31" r="2.6"/><circle cx="36.5" cy="31" r="2.6"/>'
       '<path d="M24,37 Q31,44 38,37" fill="none" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round"/>'
       '<path d="M29,19 Q31,12 36,15" fill="none" stroke="#FFFFFF" stroke-width="3.4" stroke-linecap="round"/>')
KID_SH = KID.replace('#FFFFFF', '#0A0630')
# broken: a cracked disc
BROKEN = ('<path d="M31,14 A17,17 0 1,0 31.01,14 Z M31,24 A7,7 0 1,1 30.99,24 Z" fill-rule="evenodd"/>'
          )
CRACK = '<path d="M33,13 L28,24 L34,29 L27,39 L32,44 L29,50" fill="none" stroke="{c}" stroke-width="3.2" stroke-linejoin="round"/>'
# folder: a memory card (GameCube style: notched top, label, contacts)
CARD = ('<path d="M18,12 H44 V48 Q44,51 41,51 H21 Q18,51 18,48 Z M18,12 L18,12" />'
        )
CARD_DETAIL = ('<rect x="22" y="17" width="18" height="15" rx="2" fill="{c}" fill-opacity="0.9"/>'
               '<rect x="24" y="44" width="2.5" height="5" fill="{c}"/><rect x="29" y="44" width="2.5" height="5" fill="{c}"/>'
               '<rect x="34" y="44" width="2.5" height="5" fill="{c}"/><rect x="39" y="44" width="2.5" height="5" fill="{c}" fill-opacity="0"/>')


def badges(out):
    os.makedirs(out, exist_ok=True)
    tiles = {
        'favorite': (('#FFB0CC', '#FF3A8A', '#A0105A'), sym(HEART)),
        'completed': (('#A8FFD8', '#22C880', '#0A6A48'), sym(CHECK)),
        'kidgame': (('#B8E4FF', '#3AA0FF', '#1440B0'), f'<g transform="translate(1.2 1.8)" fill="#0A0630" fill-opacity="0.35">{KID_SH}</g><g fill="#FFFFFF">{KID}</g>'),
        'broken': (('#FFD0A0', '#FF7A2A', '#B02A08'), sym(BROKEN, CRACK.format(c='#C2400E'))),
        'folder': (('#C8C0FF', '#5A48F0', '#2A1A9A'), sym(CARD, CARD_DETAIL.format(c='#3A2AC0'))),
    }
    for name, (cols, symbol) in tiles.items():
        open(f'{out}/{name}.svg', 'w').write(glass_tile(*cols, symbol))


if __name__ == '__main__':
    badges(f'{OUT}/badges')
    os.makedirs(f'{OUT}/rating', exist_ok=True)
    open(f'{OUT}/rating/star_filled.svg', 'w').write(star(True))
    open(f'{OUT}/rating/star_empty.svg', 'w').write(star(False))
    print('ok')
