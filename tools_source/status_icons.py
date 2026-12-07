"""Indigo Cube status icons: white glass glyphs with a soft halo, and LED-cell readouts like the
console's dot-matrix screens. Plain SVG shapes only (no filters), so ES-DE's SVG renderer draws them as designed.
Usage: python3 status_icons.py OUT_DIR
"""
import os
import sys

GLASS = '''<linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#FFFFFF"/><stop offset="0.55" stop-color="#E6ECFF"/><stop offset="1" stop-color="#B4BEE6"/></linearGradient>'''


def svg(w, h, body, defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs>{GLASS}{defs}</defs>{body}</svg>\n')


def halo(shape_with_stroke):
    """Two wide, faint copies under the glyph make a glow without SVG filters."""
    return (shape_with_stroke.replace('STROKE', 'stroke="#9AB4FF" stroke-opacity="0.16" stroke-width="10"')
            + shape_with_stroke.replace('STROKE', 'stroke="#C8D6FF" stroke-opacity="0.22" stroke-width="6"'))


# ------------------------------------------------------------------ battery: glass capsule with LED cells
LED = {'green': ('#7CFF5A', '#3CC828'), 'yellow': ('#FFE85A', '#E0B010'), 'orange': ('#FFB04A', '#E06A10'), 'pink': ('#FF6AA8', '#E0206A')}


def cell(x, y, w, h, col):
    hi, lo = LED[col]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.2" fill="{lo}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h * 0.45:.1f}" rx="1.2" fill="{hi}"/>')


def battery(n, col, bolt=False):
    W, H = 64, 34
    shell = (f'<rect x="3" y="3" width="52" height="28" rx="7" fill="none" STROKE/>')
    body = halo(shell)
    body += ('<rect x="3" y="3" width="52" height="28" rx="7" fill="#0C0A2A" fill-opacity="0.55" stroke="url(#g)" stroke-width="3.2"/>'
             '<rect x="56.5" y="11" width="5" height="12" rx="2" fill="url(#g)"/>'
             '<path d="M10,3 H48" stroke="#FFFFFF" stroke-opacity="0.7" stroke-width="1.2" stroke-linecap="round"/>')
    # inside of the outline: rect x3..55, y3..31 with a 3.2 stroke -> 4.6..53.4 by 4.6..29.4
    ix0, ix1, iy0, iy1 = 4.6, 53.4, 4.6, 29.4
    pad = gap = 2.6
    cw = (ix1 - ix0 - 2 * pad - 3 * gap) / 4
    ch = iy1 - iy0 - 2 * pad
    for i in range(4):
        x = round(ix0 + pad + i * (cw + gap), 2)
        if i < n:
            body += cell(x, iy0 + pad, round(cw, 2), round(ch, 2), col)
        else:
            body += f'<rect x="{x}" y="{iy0 + pad}" width="{cw:.2f}" height="{ch:.2f}" rx="1.2" fill="#FFFFFF" fill-opacity="0.08"/>'
    if bolt:
        b = '<path d="M33,4 L22,19 H30 L26,30 L38,14 H30 Z" '
        body += b + 'fill="none" stroke="#0C0A2A" stroke-width="4" stroke-linejoin="round"/>' + b + 'fill="#FFFFFF"/>'
    return svg(W, H, body)


# ------------------------------------------------------------------ wifi: three glass arcs and a dot
def wifi():
    """Three arcs centred on the dot, with even gaps (dot r3.4, arcs r10 / r18 / r26, stroke 4.6)."""
    import math
    W, H = 48, 38
    cx, cy = 24, 34
    arcs = []
    for r in (10, 18, 26):
        a = math.radians(44)
        x0, y0 = cx - r * math.sin(a), cy - r * math.cos(a)
        x1 = cx + r * math.sin(a)
        arcs.append(f'M{x0:.2f},{y0:.2f} A{r},{r} 0 0 1 {x1:.2f},{y0:.2f}')
    body = ''
    for d in arcs:
        body += f'<path d="{d}" fill="none" stroke="#B4C8FF" stroke-opacity="0.2" stroke-width="7" stroke-linecap="round"/>'
    for d in arcs:
        body += f'<path d="{d}" fill="none" stroke="url(#g)" stroke-width="4.6" stroke-linecap="round"/>'
    body += (f'<circle cx="{cx}" cy="{cy}" r="4.6" fill="#B4C8FF" fill-opacity="0.2"/>'
             f'<circle cx="{cx}" cy="{cy}" r="3.4" fill="url(#g)"/>')
    return svg(W, H, body)


# ------------------------------------------------------------------ bluetooth: rune inside a glass cube face
def bluetooth():
    W, H = 34, 38
    rune = 'M10,12 L24,25 L17,31 V7 L24,13 L10,26'
    body = ('<rect x="2" y="2" width="30" height="34" rx="8" fill="#0C0A2A" fill-opacity="0.55" stroke="url(#g)" stroke-width="2.6"/>'
            '<path d="M7,6 H27" stroke="#FFFFFF" stroke-opacity="0.45" stroke-width="1.4" stroke-linecap="round"/>')
    body += halo(f'<path d="{rune}" fill="none" STROKE stroke-linecap="round" stroke-linejoin="round"/>')
    body += f'<path d="{rune}" fill="none" stroke="url(#g)" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(W, H, body)


# ------------------------------------------------------------------ cellular: rising LED columns
def cellular():
    W, H = 44, 36
    body = ''
    for i in range(4):
        rows = i + 1
        x = 3 + i * 10.5
        for r in range(rows):
            y = 29 - r * 7.6
            body += (f'<rect x="{x}" y="{y}" width="8" height="5.6" rx="1.2" fill="#B4BEE6"/>'
                     f'<rect x="{x}" y="{y}" width="8" height="2.6" rx="1.2" fill="#FFFFFF"/>')
    return svg(W, H, body)


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    files = {
        'battery_full.svg': battery(4, 'green'),
        'battery_high.svg': battery(3, 'green'),
        'battery_medium.svg': battery(2, 'yellow'),
        'battery_low.svg': battery(1, 'orange'),
        'battery_critical.svg': battery(1, 'pink'),
        'battery_charging.svg': battery(4, 'green', bolt=True),
        'wifi.svg': wifi(),
        'bluetooth.svg': bluetooth(),
        'cellular.svg': cellular(),
    }
    for n, s in files.items():
        open(f'{out}/{n}', 'w').write(s)
    print('ok', len(files))
