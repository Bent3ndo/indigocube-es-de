"""Write theme.xml, capabilities.xml and colors.xml for Indigo Cube.

Every layout is a function of the screen's aspect ratio r (width / height). The 16:9 values are written into
the variants; each other aspect ratio gets an <aspectRatio> block holding only the properties that differ
(the same structure Pocket Pop uses).
"""
import os
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(__file__))
from schemes import SCHEMES, ORDER  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/indigo_build/theme2/indigocube-es-de'
ASPECTS = [('8:7', 8 / 7), ('1:1', 1.0), ('5:4', 1.25), ('4:3', 4 / 3), ('16:10', 1.6), ('16:9', 16 / 9), ('19.5:9', 19.5 / 9),
           ('21:9', 21 / 9)]
BASE = 16 / 9
VARIANTS = [('memoryCard', 'Memory Card: Glass Tile Grid'),
            ('cube', 'Cube: Game Play Panel'),
            ('dotMatrix', 'Dot Matrix: LED Screen')]
GEOM = {'pos', 'size', 'maxSize', 'origin', 'itemSize', 'itemSpacing', 'maxItemCount', 'tileSize', 'fontSize', 'cropSize',
        'selectedItemMargins',
        'imageCropSize', 'path', 'horizontalMargin', 'selectedBackgroundMargins', 'selectedBackgroundCornerRadius'}


def f(v):
    return f'{v:.4f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)


def pair(a, b):
    return f'{f(round(a, 4))} {f(round(b, 4))}'


# ---------------------------------------------------------------- element helpers (return (type, name, props))
def E(typ, name, **p):
    return (typ, name, p)


def sq(h, r):
    """Width fraction for a square of height h."""
    return h / r


def led_columns(r):
    w = sq(0.03, r)
    glow = sq(0.09, r)
    out = []
    for side, x in (('L', 0.1), ('R', 0.9)):
        out.append(E('image', f'ledGlow{side}', pos=pair(x, 0.5), origin='0.5 0.5', size=pair(glow, 0.84),
                     path='./assets/schemes/${schemeId}/led_glow.png', interpolation='linear', zIndex=4))
        out.append(E('image', f'led{side}', pos=pair(x, 0.5), origin='0.5 0.5', size=pair(w, 0.81),
                     path='./assets/schemes/${schemeId}/led.png', tile='true', tileSize=pair(0, 0.03), interpolation='linear', zIndex=5))
    return out


def chrome(view, r, title=None):
    """Background, header and helpsystem shared by every layout."""
    els = [
        E('image', 'bgFill', pos='0 0', origin='0 0', size='1 1', path='./assets/shared/white.png', color='000000FF', zIndex=0),
        E('image', 'bgGrid', pos='0.5 0.5', origin='0.5 0.5', size='1 1', path='./assets/shared/grid_cell.png', tile='true',
          tileSize=pair(0, 0.05), color='${gridColor}', zIndex=1),
        E('image', 'bgVignette', pos='0 0', origin='0 0', size='1 1', path='./assets/shared/vignette.png', interpolation='linear', zIndex=2),
        E('clock', 'clock', pos=pair(0.965, 0.055), origin='1 0.5', color='${onBgSoft}', fontPath='${fontMain}', fontSize='${fsSmall}'),
    ]
    if title:
        els.append(E('text', 'topLabel', pos=pair(0.5, 0.07), origin='0.5 0.5', size=pair(0.7, 0.06), text=title,
                     horizontalAlignment='center', color='${onBg}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=40))
    return els


# ---------------------------------------------------------------- MEMORY CARD layout
def grid_geom(x0, x1, y, h, ih, r, gap_x, gap_y):
    """Grid whose tiles span exactly x0..x1. ES-DE packs grid columns from the left and leaves any spare width on the
    right, so the column count is chosen first and the spacing stretched so the last column ends at x1."""
    iw = sq(ih, r)
    W = x1 - x0
    n = max(2, int((W + gap_x) // (iw + gap_x)))
    sp = (W - n * iw) / (n - 1)
    return dict(pos=pair(x0, y), origin='0 0', size=pair(W + 0.0005, h), itemSize=pair(iw, ih),
                itemSpacing=f'{f(round(sp, 5))} {f(gap_y)}')


def memory_card(r, view):
    els = []
    barY, barH = 0.785, 0.15
    if view == 'system':
        ih = 0.15
        els += [
            E('grid', 'systemGrid', **grid_geom(0.08, 0.92, 0.145, 0.52, ih, r, sq(0.032, r), 0.03),
              staticImage='./art/icons/${system.theme}.webp', defaultImage='./art/icons/default.webp', imageInterpolation='linear',
              imageRelativeScale='0.74', imageFit='contain', backgroundImage='./assets/schemes/${schemeId}/tile.png',
              selectorImage='./assets/schemes/${schemeId}/tile_sel.png', selectorLayer='middle',
              itemScale='1.28', scaleInwards='true',
              unfocusedItemOpacity='0.92', zIndex=50),
        ]
        iw = sq(0.115, r)
        tx = 0.1 + iw + 0.025
        els += [
            E('image', 'infoBar', pos=pair(0.5, barY), origin='0.5 0.5', size=pair(0.84, barH),
              path='./assets/schemes/${schemeId}/infobar.png', interpolation='linear', zIndex=30),
            E('image', 'barIcon', pos=pair(0.1, barY), origin='0 0.5', size=pair(iw, 0.115),
              path='./art/icons/${system.theme}.webp', default='./art/icons/default.webp', interpolation='linear', zIndex=35),
            E('text', 'systemName', pos=pair(tx, barY - 0.032), origin='0 0.5', size=pair(0.9 - tx, 0.062), text='${system.fullName}',
              horizontalAlignment='left', color='${barText}', fontPath='${fontBold}', fontSize='${fsBig}', zIndex=40),
            E('image', 'countChip', pos=pair(tx, barY + 0.036), origin='0 0.5', size=pair(0.09, 0.048),
              path='./assets/schemes/${schemeId}/chip.png', interpolation='linear', zIndex=38),
            E('text', 'gameCount', pos=pair(tx + 0.045, barY + 0.036), origin='0.5 0.5', size=pair(0.09, 0.048),
              systemdata='gamecountGamesNoText', horizontalAlignment='center', color='${barText}', fontPath='${fontBold}', fontSize='${fsSmall}', zIndex=40),
            E('text', 'gameCountLabel', pos=pair(tx + 0.105, barY + 0.036), origin='0 0.5', size=pair(0.3, 0.048), text='${langGames}',
              horizontalAlignment='left', color='${barText}', fontPath='${fontMain}', fontSize='${fsSmall}', zIndex=40),
        ]
    else:
        ih = 0.14
        mw = min(0.19, sq(0.26, r))
        tx = 0.1 + mw + 0.03
        els += [
            E('text', 'systemHeader', pos=pair(0.08, 0.07), origin='0 0.5', size=pair(0.55, 0.07), text='${system.fullName}',
              horizontalAlignment='left', color='${onBg}', fontPath='${fontBold}', fontSize='${fsBig}', zIndex=40),
            E('grid', 'gameGrid', **grid_geom(0.08, 0.92, 0.135, 0.55, ih, r, sq(0.03, r), 0.028), imageType='${gridImageType}',
              defaultImage='./assets/shared/noart.png', backgroundImage='./assets/schemes/${schemeId}/tile.png',
              selectorImage='./assets/schemes/${schemeId}/tile_sel.png', selectorLayer='middle', imageFit='${gridImageFit}',
              imageRelativeScale='0.72', itemScale='1.28',
              scaleInwards='true', unfocusedItemOpacity='0.92', zIndex=50),
            E('image', 'infoBar', pos=pair(0.5, barY), origin='0.5 0.5', size=pair(0.84, barH),
              path='./assets/schemes/${schemeId}/infobar.png', interpolation='linear', zIndex=30),
            E('image', 'marquee', pos=pair(0.1 + mw / 2, barY), origin='0.5 0.5', maxSize=pair(mw, 0.11), imageType='marquee, cover',
              interpolation='linear', zIndex=35),
            E('text', 'gameName', pos=pair(tx, barY - 0.032), origin='0 0.5', size=pair(0.9 - tx, 0.06), metadata='name',
              horizontalAlignment='left', color='${barText}', fontPath='${fontBold}', fontSize='${fsMid}', zIndex=40),
        ]
        cw_ = 0.17 * 1.78 / r
        els += info_chips(tx, barY + 0.036, 0.9 - tx - cw_ - 0.01, 0.046, r, ['players', 'year', 'genre'],
                          text='${barText}', icon='${barText}')
        els.append(E('gamelistinfo', 'gamelistInfo', pos=pair(0.9, barY + 0.036), origin='1 0.5', size=pair(cw_, 0.046),
                     horizontalAlignment='right', color='${barText}', fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40))
    return els


# ---------------------------------------------------------------- CUBE layout
def carousel_margin(cw, ih, n, r, gap=0.025):
    """Extra space either side of the selected item so that the neighbouring icons sit fully outside the cube frame."""
    step = 1.0 / n                      # horizontal carousel: items spaced evenly across its width (full screen)
    return max(0.0, round(cw / 2 + gap + sq(ih, r) / 2 - step, 4))


def cube_dims(r, hmax=0.54, wmax=0.4):
    h = min(hmax, wmax * r)
    return sq(h, r), h


def cube(r, view):
    els = []
    if view == 'system':
        ih = 0.22
        cw, ch = sq(0.5, r), 0.5
        n = 5 if r >= 1.55 else 3
        margin = carousel_margin(cw, ih, n, r)
        els += [
            E('image', 'cubeFrame', pos=pair(0.5, 0.42), origin='0.5 0.5', size=pair(cw, ch),
              path='./assets/schemes/${schemeId}/cube.png', interpolation='linear', zIndex=40),
            E('carousel', 'systemCarousel', type='horizontal', pos=pair(0.5, 0.42), origin='0.5 0.5', size=pair(1, 0.5),
              staticImage='./art/icons/${system.theme}.webp', defaultImage='./art/icons/default.webp', imageInterpolation='linear',
              itemSize=pair(sq(ih, r), ih), itemScale='1.6', maxItemCount=n, selectedItemMargins=pair(margin, margin),
              unfocusedItemOpacity='1', unfocusedItemDimming='0.38', unfocusedItemSaturation='0.55', color='00000000', zIndex=50),
            E('text', 'systemName', pos=pair(0.5, 0.75), origin='0.5 0.5', size=pair(0.9, 0.08), text='${system.fullName}',
              horizontalAlignment='center', color='${onBg}', fontPath='${fontBold}', fontSize='${fsHuge}', zIndex=60),
            E('text', 'gameCount', pos=pair(0.5, 0.83), origin='0.5 0.5', size=pair(0.6, 0.05), systemdata='gamecountGames',
              horizontalAlignment='center', color='${onBgSoft}', fontPath='${fontMain}', fontSize='${fsSmall}', zIndex=60),
        ]
    else:
        cw, ch = cube_dims(r)
        cx, cy = 0.72, 0.4
        iw = cw * 0.74
        els += [
            E('textlist', 'gameList', pos=pair(0.06, 0.13), size=pair(0.42, 0.72), fontPath='${fontMain}', fontSize='${fsList}',
              lineSpacing='1.35', primaryColor='${onBg}', secondaryColor='${accentColor}', selectedColor='${selectedText}',
              selectorColor='00000000', selectedBackgroundColor='${selectorColor}', selectedBackgroundMargins='0.008 0',
              selectedBackgroundCornerRadius='0.3', horizontalMargin='0.012', zIndex=50),
            E('image', 'cubePanel', pos=pair(cx, cy), origin='0.5 0.5', size=pair(cw, ch),
              path='./assets/schemes/${schemeId}/cube.png', interpolation='linear', zIndex=30),
            E('text', 'panelTitle', pos=pair(cx, cy - ch * 0.33), origin='0.5 0.5', size=pair(iw, ch * 0.13), text='${langGameplay}',
              horizontalAlignment='center', color='FFFFFFFF', fontPath='${fontBold}', fontSize='${fsBig}', zIndex=40),
            E('image', 'marquee', pos=pair(cx, cy - ch * 0.04), origin='0.5 0.5', maxSize=pair(iw, ch * 0.3), imageType='marquee, cover',
              interpolation='linear', zIndex=40),
            E('image', 'nameBand', pos=pair(cx, cy + ch * 0.27), origin='0.5 0.5', size=pair(cw * 0.74, ch * 0.2),
              path='./assets/shared/white.png', color='FFFFFF22', zIndex=35),
            E('text', 'gameName', pos=pair(cx - iw / 2 + 0.012 * 1.78 / r, cy + ch * 0.225), origin='0 0.5',
              size=pair(iw - 0.024 * 1.78 / r, ch * 0.09), metadata='name', horizontalAlignment='left', color='FFFFFFFF',
              fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40),
            E('datetime', 'releaseYear', pos=pair(cx - iw / 2 + 0.012 * 1.78 / r, cy + ch * 0.315), origin='0 0.5',
              size=pair((EM['year'] + 0.4) * FS_INFO / r, ch * 0.08), metadata='releasedate', format='%Y', defaultValue='----',
              horizontalAlignment='left', color='${accentColor}', fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40),
            E('text', 'developer', pos=pair(cx - iw / 2 + 0.012 * 1.78 / r + (EM['year'] + 0.9) * FS_INFO / r, cy + ch * 0.315),
              origin='0 0.5', size=pair(iw - 0.024 * 1.78 / r - (EM['year'] + 0.9) * FS_INFO / r, ch * 0.08), metadata='developer',
              horizontalAlignment='left', color='FFFFFFFF', fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40),
            E('text', 'description', pos=pair(cx, cy + ch / 2 + 0.02), origin='0.5 0', size=pair(min(0.44, cw * 1.05), 0.84 - (cy + ch / 2 + 0.02)),
              metadata='description', container='true', horizontalAlignment='left', color='${onBgSoft}', fontPath='${fontMain}',
              fontSize='${fsBlurb}', lineSpacing='1.3', zIndex=40),
            E('text', 'systemHeader', pos=pair(0.06, 0.07), origin='0 0.5', size=pair(0.55, 0.07), text='${system.fullName}',
              horizontalAlignment='left', color='${onBg}', fontPath='${fontBold}', fontSize='${fsBig}', zIndex=40),
        ]
    return els


# ---------------------------------------------------------------- DOT MATRIX layout
def dot_matrix(r, view):
    els = led_columns(r)
    if view == 'system':
        ih = 0.26
        els += [
            E('text', 'topLabel', pos=pair(0.5, 0.11), origin='0.5 0.5', size=pair(0.7, 0.06), text='${langChoose}',
              horizontalAlignment='center', color='${onBg}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=40),
            E('carousel', 'systemCarousel', type='horizontal', pos=pair(0.5, 0.36), origin='0.5 0.5', size=pair(0.7, 0.32),
              staticImage='./art/icons/${system.theme}.webp', defaultImage='./art/icons/default.webp', imageInterpolation='linear',
              itemSize=pair(sq(ih, r), ih), itemScale='1.0', maxItemCount=1, unfocusedItemOpacity='0.1', color='00000000', zIndex=50),
            E('text', 'arrowLeft', pos=pair(0.5 - sq(0.22, r), 0.36), origin='0.5 0.5', size=pair(0.06, 0.08), text='◀',
              horizontalAlignment='center', color='${ledColor}', fontPath='${fontDots}', fontSize='${fsDotsBig}', zIndex=55),
            E('text', 'arrowRight', pos=pair(0.5 + sq(0.22, r), 0.36), origin='0.5 0.5', size=pair(0.06, 0.08), text='▶',
              horizontalAlignment='center', color='${ledColor}', fontPath='${fontDots}', fontSize='${fsDotsBig}', zIndex=55),
            E('text', 'nameLabel', pos=pair(0.5, 0.56), origin='0.5 0.5', size=pair(0.6, 0.05), text='${langSystem}',
              horizontalAlignment='center', color='${ledColor}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=55),
            E('text', 'systemName', pos=pair(0.5, 0.645), origin='0.5 0.5', size=pair(0.74, 0.1), text='${system.fullName}',
              horizontalAlignment='center', color='${ledColor}', fontPath='${fontDots}', fontSize='${fsDotsBig}', letterCase='uppercase', zIndex=55),
            E('text', 'countLabel', pos=pair(0.5, 0.75), origin='0.5 0.5', size=pair(0.6, 0.05), text='${langGames}',
              horizontalAlignment='center', color='${ledColor}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=55),
            E('text', 'gameCount', pos=pair(0.5, 0.825), origin='0.5 0.5', size=pair(0.6, 0.08), systemdata='gamecountGamesNoText',
              horizontalAlignment='center', color='${ledColor}', fontPath='${fontDots}', fontSize='${fsDotsBig}', zIndex=55),
        ]
    else:
        lx, rx = 0.15, 0.53
        els += [
            E('text', 'topLabel', pos=pair(0.5, 0.11), origin='0.5 0.5', size=pair(0.7, 0.06), text='${langBegin}',
              horizontalAlignment='center', color='${onBg}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=40),
            E('textlist', 'gameList', pos=pair(lx, 0.17), size=pair(0.35, 0.68), fontPath='${fontMain}', fontSize='${fsListS}',
              lineSpacing='1.4', primaryColor='${onBg}', secondaryColor='${ledColor}', selectedColor='${selectedText}',
              selectorColor='00000000', selectedBackgroundColor='${selectorColor}', selectedBackgroundMargins='0.006 0',
              selectedBackgroundCornerRadius='0.2', horizontalMargin='0.01', zIndex=50),
            E('text', 'bigName', pos=pair(rx, 0.17), origin='0 0', size=pair(0.32, 0.16), metadata='name', letterCase='uppercase',
              horizontalAlignment='left', verticalAlignment='top', color='${ledColor}', fontPath='${fontDots}', fontSize='${fsDots}',
              lineSpacing='1.25', zIndex=55),
            E('image', 'marquee', pos=pair(rx, 0.4), origin='0 0.5', maxSize=pair(0.32, 0.1), imageType='marquee, cover', interpolation='linear', zIndex=55),
            E('text', 'gameName', pos=pair(rx, 0.49), origin='0 0.5', size=pair(0.32, 0.05), metadata='name',
              horizontalAlignment='left', color='${onBg}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=55),
            E('datetime', 'releaseYear', pos=pair(rx, 0.545), origin='0 0.5', size=pair(0.08, 0.045), metadata='releasedate', format='%Y',
              horizontalAlignment='left', color='${onBg}', fontPath='${fontMain}', fontSize='${fsSmall}', zIndex=55),
            E('text', 'developer', pos=pair(rx + 0.08, 0.545), origin='0 0.5', size=pair(0.24, 0.045), metadata='developer',
              horizontalAlignment='left', color='${onBg}', fontPath='${fontMain}', fontSize='${fsSmall}', zIndex=55),
            E('text', 'description', pos=pair(rx, 0.585), origin='0 0', size=pair(0.32, 0.27), metadata='description', container='true',
              horizontalAlignment='left', color='${onBgSoft}', fontPath='${fontMain}', fontSize='${fsBlurb}', lineSpacing='1.3', zIndex=55),
        ]
    return els



# ================================================================ EXTENDED LAYOUTS
SCR = (1154, 900, 70)                     # screen.png size and bevel (window is 4:3), see assets2.py
PANEL_AR = 1400 / 380                     # ledpanel.png aspect
FACT_BOX = (80 / 1400, 60 / 380, 1240 / 1400, 260 / 380)   # facts image inside the LED panel
BADGES = ['favorite', 'completed', 'kidgame', 'broken', 'folder']


CUR = {'r': BASE}
FS_INFO = 0.027                            # info chips / rows: one font and size everywhere (fsInfo)
FS_LIST_MAX = 0.05                         # list font at the "large" option, for bubble margins
# text widths in Indigo Cube Sans, in ems (measured): longest typical values
EM = {'players': 1.9, 'year': 2.7, 'played': 6.7, 'genre': 6.2}


def game_list(x=0.06, y=0.13, w=0.4, h=0.72, small=False, sec='${accentColor}'):
    return E('textlist', 'gameList', pos=pair(x, y), size=pair(w, h), fontPath='${fontMain}',
             fontSize='${fsListS}' if small else '${fsList}', lineSpacing='1.4' if small else '1.35',
             primaryColor='${onBg}', secondaryColor=sec, selectedColor='${selectedText}',
             selectorColor='00000000', selectedBackgroundColor='${selectorColor}', zIndex=50)


def fix_textlist(p, r):
    """The selection bubble is a pill as tall as the selector (1.5x the font). Its rounded ends need side margins at
    least as wide as their radius, and the list's horizontal margin must be at least the bubble's left margin, or
    ES-DE clips the first and last letters."""
    rad = FS_LIST_MAX * 1.5 / 2                 # bubble end radius, in screen heights, at the largest font option
    m = (rad + 0.008) / r                       # side margin, in screen widths
    p['horizontalMargin'] = f(round(m, 4))
    p['selectedBackgroundMargins'] = pair(m, m)
    p['selectedBackgroundCornerRadius'] = f(round(rad / r, 4))
    return p


def header(x=0.06):
    return E('text', 'systemHeader', pos=pair(x, 0.07), origin='0 0.5', size=pair(0.55, 0.07), text='${system.fullName}',
             horizontalAlignment='left', color='${onBg}', fontPath='${fontBold}', fontSize='${fsBig}', zIndex=40)


FRAME_CANVAS = (1140, 600, 46)            # art/frames/<system>.png: canvas width, height and bevel (see frames.py)


def screen(cx, top, bw, bh, r, kind='image', image_type='screenshot, titlescreen', tag='screen'):
    """Glass screen frame for the current system. Each system has its own frame (art/frames/<system>.png) whose window
    matches the shape of that system's screenshots, drawn on a shared canvas; the media is given maxSize equal to the
    canvas's window area, so ES-DE scales it to exactly the drawn window - no cropping and no bars.
    Returns (elements, canvas width, canvas height)."""
    CW, CH, B = FRAME_CANVAS
    ca = CW / CH
    h = min(bh, bw * r / ca)
    w = h * ca / r
    # media fits the window drawn for this system's shape (CUR['frame_a']; 16:9 = the default frame)
    a = CUR.get('frame_a', 16 / 9)
    wh = min(CH - 2 * B, (CW - 2 * B) / a)
    mw, mh = w * wh * a / CW, h * wh / CH
    cy = top + h / 2
    els = [E('image', f'{tag}Back', pos=pair(cx, cy), origin='0.5 0.5', size=pair(w, h),
             path='./art/frames/back/${system.theme}.webp', default='./art/frames/back/default.webp',
             interpolation='linear', zIndex=28)]
    if kind == 'video':
        els.append(E('video', f'{tag}Video', pos=pair(cx, cy), origin='0.5 0.5', maxSize=pair(mw, mh),
                     imageMaxSize=pair(mw, mh), imageType=image_type, delay='1.2', fadeInTime='0.6', pillarboxes='false',
                     zIndex=30))
    else:
        els.append(E('image', f'{tag}Image', pos=pair(cx, cy), origin='0.5 0.5', maxSize=pair(mw, mh), imageType=image_type,
                     interpolation='linear', zIndex=30))
    # the glass frame goes on top, so its bevel hides any screenshot that is slightly larger than the window
    els.append(E('image', f'{tag}Frame', pos=pair(cx, cy), origin='0.5 0.5', size=pair(w, h),
                 path='./art/frames/${system.theme}.webp', default='./art/frames/default.webp', color='${frameTint}',
                 interpolation='linear', zIndex=32))
    return els, w, h


def badges(x, y, h, origin='1 0.5', align='right', name='badges'):
    p = dict(pos=pair(x, y), origin=origin, size=pair(0.2, h), horizontalAlignment=align, lines='1', itemsPerLine='5',
             slots=', '.join(BADGES))
    for b in BADGES:
        p[f'customBadgeIcon:{b}'] = f'./assets/badges/{b}.svg'
    p['zIndex'] = 45
    return E('badges', name, **p)


INFO = {
    'players': ('players', lambda n: E('text', n, metadata='players', defaultValue='1')),
    'year': ('calendar', lambda n: E('datetime', n, metadata='releasedate', format='%Y', defaultValue='----')),
    'played': ('clock', lambda n: E('datetime', n, metadata='lastplayed', displayRelative='true')),
    'genre': ('genre', lambda n: E('text', n, metadata='genre', defaultValue='${langUnknown}')),
}


def info_chips(x, y, wmax, h, r, fields, text='${onBg}', icon='${accentColor}', prefix='info', align='left'):
    """A row of chips (frame, icon, value) sized to fit their values in Indigo Cube Sans at one font size.
    The last field takes whatever width is left (long genres are cut with an ellipsis by ES-DE)."""
    pad, gap, ic = 0.012, 0.01, h * 0.58        # in screen heights
    widths = []
    for k in fields:
        widths.append((pad + ic + pad * 0.7 + EM[k] * FS_INFO + pad) / r)
    total = sum(widths) + gap / r * (len(fields) - 1)
    if total > wmax:                             # squeeze the flexible (last) chip first
        widths[-1] = max(widths[-1] - (total - wmax), (pad * 2 + ic + 2.0 * FS_INFO) / r)
    elif align == 'fill':                        # stretch the last chip to the full width
        widths[-1] += wmax - total
    els = []
    xx = x
    for k, cw in zip(fields, widths):
        icon_name, make = INFO[k]
        n = f'{prefix}{k.capitalize()}'
        els.append(E('image', f'{n}Chip', pos=pair(xx, y), origin='0 0.5', size=pair(cw, h),
                     path='./assets/schemes/${schemeId}/chip.png', interpolation='linear', zIndex=38))
        els.append(E('image', f'{n}Icon', pos=pair(xx + pad / r, y), origin='0 0.5', size=pair(ic / r, ic),
                     path=f'./assets/icons/{icon_name}.png', color=icon + 'FF', interpolation='linear', zIndex=40))
        tx = xx + (pad + ic + pad * 0.7) / r
        typ, name, p = make(n)
        p.update(pos=pair(tx, y), origin='0 0.5', size=pair(max(0.01, xx + cw - tx - pad / r * 0.6), h),
                 horizontalAlignment='left', color=text, fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40)
        els.append(E(typ, name, **p))
        xx += cw + gap / r
    return els


def details(x, y, w, bottom=0.86, blurb=True, name=True, r=None, text='${onBg}', icon='${accentColor}'):
    """Name, rating and badges, info chips (players / year / genre), developer and (optionally) the description."""
    r = r or CUR['r']
    els = []
    if name:
        els.append(E('text', 'gameName', pos=pair(x, y), origin='0 0.5', size=pair(w, 0.06), metadata='name',
                     horizontalAlignment='left', color='${onBg}', fontPath='${fontBold}', fontSize='${fsMid}', zIndex=40))
        y += 0.06
    els.append(E('rating', 'rating', pos=pair(x, y), origin='0 0.5', size=pair(0, 0.036),
                 filledPath='./assets/rating/star_filled.svg', unfilledPath='./assets/rating/star_empty.svg', zIndex=40))
    els.append(badges(x + w, y, 0.042))
    y += 0.055
    els += info_chips(x, y, w, 0.048, r, ['players', 'year', 'genre'], align='fill', text=text, icon=icon)
    y += 0.05
    els.append(E('text', 'developer', pos=pair(x, y), origin='0 0.5', size=pair(w, 0.044), metadata='developer',
                 horizontalAlignment='left', color='${onBgSoft}', fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40))
    y += 0.035
    if blurb and bottom - y > 0.06:
        els.append(E('text', 'description', pos=pair(x, y), origin='0 0', size=pair(w, bottom - y), metadata='description',
                     container='true', horizontalAlignment='left', color='${onBgSoft}', fontPath='${fontMain}',
                     fontSize='${fsBlurb}', lineSpacing='1.3', zIndex=40))
    return els


def led_facts(cx, cy, h, r, origin_x=0.5):
    """LED read-out panel holding the console facts for the selected system."""
    w = h * PANEL_AR / r
    x0 = cx - w * origin_x
    fx, fy, fw, fh = FACT_BOX
    return [
        E('image', 'factsPanel', pos=pair(x0, cy), origin='0 0.5', size=pair(w, h),
          path='./assets/schemes/${schemeId}/ledpanel.png', interpolation='linear', zIndex=30),
        E('image', 'facts', pos=pair(x0 + w * fx, cy - h / 2 + h * fy), origin='0 0', size=pair(w * fw, h * fh),
          path='./assets/sysinfo/${system.theme}.webp', default='./assets/sysinfo/default.webp', color='${ledColor}FF',
          interpolation='linear', zIndex=35),
    ] + facts_labels(x0 + w * fx, cy - h / 2 + h * fy, w * fw, h * fh), w


# label positions in the 1240 x 260 facts image (assets2.py draws only the values)
FACT_LABELS = [('maker', 0, 0), ('year', 0, 138), ('type', 650, 0), ('media', 650, 138)]


def facts_labels(fx0, fy0, fw, fh):
    """Translated labels above each LED value (Maker, Year, Type, Media)."""
    els = []
    for key, x, y in FACT_LABELS:
        els.append(E('text', f'factsLabel{key.capitalize()}', pos=pair(fx0 + x / 1240 * fw, fy0 + (y + 2) / 260 * fh),
                     origin='0 0', size=pair(590 / 1240 * fw, 40 / 260 * fh), text='${lang' + key.capitalize() + '}',
                     horizontalAlignment='left', verticalAlignment='top', color='${ledColor}99', fontPath='${fontMain}',
                     fontSize=f(round(30 / 260 * fh * 1.12, 4)), zIndex=36))
    return els


# ---------------------------------------------------------------- system views
def sys_grid(r):
    return memory_card(r, 'system')


def sys_cube(r):
    return cube(r, 'system')


def sys_dots(r):
    return dot_matrix(r, 'system')


def sys_grid_info(r):
    ih = 0.125
    els = [
        E('grid', 'systemGrid', **grid_geom(0.08, 0.92, 0.13, 0.475, ih, r, sq(0.03, r), 0.03),
          staticImage='./art/icons/${system.theme}.webp', defaultImage='./art/icons/default.webp', imageInterpolation='linear',
          imageRelativeScale='0.74', imageFit='contain', backgroundImage='./assets/schemes/${schemeId}/tile.png',
          selectorImage='./assets/schemes/${schemeId}/tile_sel.png', selectorLayer='middle',
          itemScale='1.2', scaleInwards='true',
          unfocusedItemOpacity='0.92', zIndex=50),
    ]
    ph = min(0.18, 0.42 * r / PANEL_AR)
    fe, pw = led_facts(0.92, 0.755, ph, r, origin_x=1.0)
    iw = sq(0.09, r)
    tx = 0.08 + iw + 0.02
    nw = max(0.12, 0.92 - pw - 0.03 - tx)
    els += fe + [
        E('image', 'barIcon', pos=pair(0.08, 0.755), origin='0 0.5', size=pair(iw, 0.09),
          path='./art/icons/${system.theme}.webp', default='./art/icons/default.webp', interpolation='linear', zIndex=35),
        E('text', 'systemName', pos=pair(tx, 0.735), origin='0 0.5', size=pair(nw, 0.1), text='${system.fullName}',
          horizontalAlignment='left', verticalAlignment='bottom', lineSpacing='1.05', color='${onBg}', fontPath='${fontBold}',
          fontSize='${fsMid}', zIndex=40),
        E('text', 'gameCount', pos=pair(tx, 0.81), origin='0 0.5', size=pair(nw, 0.045), systemdata='gamecountGames',
          horizontalAlignment='left', color='${accentColor}', fontPath='${fontMain}', fontSize='${fsSmall}', zIndex=40),
    ]
    return els


def sys_dots_info(r):
    """Dot matrix system view with the LED console-facts panel in place of the game count read-out."""
    els = [e for e in dot_matrix(r, 'system') if e[1] not in ('nameLabel', 'countLabel', 'gameCount')]
    for i, (t, n, p) in enumerate(els):
        if n == 'systemName':
            els[i] = (t, n, dict(p, pos=pair(0.5, 0.56)))
    els.append(E('text', 'gameCount', pos=pair(0.5, 0.625), origin='0.5 0.5', size=pair(0.6, 0.05), systemdata='gamecountGames',
                 horizontalAlignment='center', color='${onBgSoft}', fontPath='${fontMain}', fontSize='${fsSmall}', zIndex=55))
    ph = min(0.17, 0.66 * r / PANEL_AR)
    fe, _ = led_facts(0.5, 0.77, ph, r)
    return els + fe


def sys_cube_info(r):
    ih = 0.18
    cw, ch = sq(0.4, r), 0.4
    n = 5 if r >= 1.55 else 3
    margin = carousel_margin(cw, ih, n, r)
    ph = min(0.16, 0.62 * r / PANEL_AR)
    fe, _ = led_facts(0.5, 0.775, ph, r)
    return [
        E('image', 'cubeFrame', pos=pair(0.5, 0.35), origin='0.5 0.5', size=pair(cw, ch),
          path='./assets/schemes/${schemeId}/cube.png', interpolation='linear', zIndex=40),
        E('carousel', 'systemCarousel', type='horizontal', pos=pair(0.5, 0.35), origin='0.5 0.5', size=pair(1, 0.4),
          staticImage='./art/icons/${system.theme}.webp', defaultImage='./art/icons/default.webp', imageInterpolation='linear',
          itemSize=pair(sq(ih, r), ih), itemScale='1.6', maxItemCount=n, selectedItemMargins=pair(margin, margin),
          unfocusedItemOpacity='1', unfocusedItemDimming='0.38', unfocusedItemSaturation='0.55', color='00000000', zIndex=50),
        E('text', 'systemName', pos=pair(0.5, 0.6), origin='0.5 0.5', size=pair(0.9, 0.07), text='${system.fullName}',
          horizontalAlignment='center', color='${onBg}', fontPath='${fontBold}', fontSize='${fsBig}', zIndex=60),
        E('text', 'gameCount', pos=pair(0.5, 0.655), origin='0.5 0.5', size=pair(0.6, 0.045), systemdata='gamecountGames',
          horizontalAlignment='center', color='${onBgSoft}', fontPath='${fontMain}', fontSize='${fsSmall}', zIndex=60),
    ] + fe


# ---------------------------------------------------------------- gamelist views
def gl_grid(r):
    return memory_card(r, 'gamelist')


def gl_panel(r):
    return cube(r, 'gamelist')


def gl_dots(r):
    return dot_matrix(r, 'gamelist')


def family(style, r):
    """Pieces shared by every game-list layout of one family (Memory Card, Cube, Dot Matrix)."""
    if style == 'dots':
        pre = led_columns(r) + [E('text', 'topLabel', pos=pair(0.5, 0.07), origin='0.5 0.5', size=pair(0.6, 0.06),
                                  text='${system.fullName}', horizontalAlignment='center', color='${onBg}',
                                  fontPath='${fontMain}', fontSize='${fsMid}', zIndex=40)]
        return dict(pre=pre, lx=0.15, lw=0.34, x0=0.52, x1=0.86, top=0.12, small=True, sec='${ledColor}',
                    text='${ledColor}', icon='${ledColor}', box='ledpanel.png', bar='ledpanel.png')
    return dict(pre=[header(0.06)], lx=0.06, lw=0.4, x0=0.5, x1=0.94, top=0.115, small=False, sec='${accentColor}',
                text='${onBg}', icon='${accentColor}', box='box.png',
                bar='infobar.png' if style == 'card' else 'box.png')


def flist(F, h=0.73):
    return game_list(F['lx'], 0.13, F['lw'], h, small=F['small'], sec=F['sec'])


def marquee_panel(style, cx, cy, w, mh):
    """Marquee on a backing in the family's style: purple bar (Memory Card), glass bevel (Cube), LED panel (Dot Matrix)."""
    if style == 'card':
        els = [E('image', 'marqueeBack', pos=pair(cx, cy), origin='0.5 0.5', size=pair(w, mh),
                 path='./assets/schemes/${schemeId}/infobar.png', interpolation='linear', zIndex=34)]
    elif style == 'cube':
        els = [E('image', 'marqueeBack', pos=pair(cx, cy), origin='0.5 0.5', size=pair(w * 0.97, mh * 0.85),
                 path='./assets/shared/white.png', color='05040CDD', zIndex=33),
               E('image', 'marqueeFrame', pos=pair(cx, cy), origin='0.5 0.5', size=pair(w, mh),
                 path='./assets/schemes/${schemeId}/mframe.png', interpolation='linear', zIndex=36)]
    else:
        els = [E('image', 'marqueeBack', pos=pair(cx, cy), origin='0.5 0.5', size=pair(w, mh),
                 path='./assets/schemes/${schemeId}/ledpanel.png', interpolation='linear', zIndex=34)]
    return els + [E('image', 'marquee', pos=pair(cx, cy), origin='0.5 0.5', maxSize=pair(w * 0.8, mh * 0.74),
                    imageType='marquee', interpolation='linear', zIndex=37)]


def rating(x, y, h=0.036, origin='0 0.5'):
    return E('rating', 'rating', pos=pair(x, y), origin=origin, size=pair(0, h),
             filledPath='./assets/rating/star_filled.svg', unfilledPath='./assets/rating/star_empty.svg', zIndex=40)


def gl_screen(r, kind, style):
    F = family(style, r)
    x0, x1 = F['x0'], F['x1']
    w = x1 - x0
    els, fw, h = screen((x0 + x1) / 2, F['top'], w, 0.38, r, kind=kind)
    return F['pre'] + [flist(F)] + els + details(x0, F['top'] + h + 0.04, w, text=F['text'], icon=F['icon'])


def gl_shot_marquee(r, style):
    F = family(style, r)
    x0, x1 = F['x0'], F['x1']
    w, cx = x1 - x0, (x0 + x1) / 2
    els, fw, h = screen(cx, F['top'], w, 0.47, r, kind='image')
    mtop = F['top'] + h + 0.025
    mh = min(0.12, 0.79 - mtop)
    return (F['pre'] + [flist(F)] + els + marquee_panel(style, cx, mtop + mh / 2, w, mh)
            + [rating(x1, 0.84, origin='1 0.5')]
            + info_chips(x0, 0.84, w - 0.22 / r, 0.048, r, ['year', 'genre'], text=F['text'], icon=F['icon']))


CASE = (800, 22, 30)                       # art/cases canvas size, rim and spine (see cases.py)
CASE_DEFAULT = 0.72


def game_case(cx, cy, cw, ch, r):
    """Glass game case for the current system, square canvas cw x ch, with the cover scaled into its window."""
    CS, RIM, SP = CASE
    a = CUR.get('case_a', CASE_DEFAULT)
    aw, ah = CS - 2 * RIM - SP, CS - 2 * RIM
    wh = min(ah, aw / a)
    ww = wh * a
    margin = (CS - (ww + 2 * RIM + SP)) / 2                      # empty canvas either side of a narrow case
    cx = cx - margin / CS * cw                                    # keep the case's left edge on the column edge
    wx = margin + RIM + SP + ww / 2                               # window centre in canvas pixels
    ccx = cx - cw / 2 + wx / CS * cw
    return [
        E('image', 'coverCaseBack', pos=pair(cx, cy), origin='0.5 0.5', size=pair(cw, ch),
          path='./art/cases/back/${system.theme}.webp', default='./art/cases/back/default.webp', interpolation='linear',
          zIndex=29),
        E('image', 'cover', pos=pair(ccx, cy), origin='0.5 0.5', maxSize=pair(cw * ww / CS, ch * wh / CS),
          imageType='cover, 3dbox', interpolation='linear', zIndex=30),
        E('image', 'coverCase', pos=pair(cx, cy), origin='0.5 0.5', size=pair(cw, ch),
          path='./art/cases/${system.theme}.webp', default='./art/cases/default.webp', color='${frameTint}',
          interpolation='linear', zIndex=31),
    ]


def gl_cover(r, style):
    F = family(style, r)
    x0, x1 = F['x0'], F['x1']
    ch = min(0.36, (x1 - x0) * 0.45 * r)
    cw = ch / r
    cx, cy = x0 + cw / 2, 0.13 + ch / 2
    dx = x0 + cw + 0.025
    dw = x1 - dx
    els = F['pre'] + [flist(F),  # (the details column starts after the square case box)
                      ] + game_case(cx, cy, cw, ch, r) + [
                      E('text', 'gameName', pos=pair(dx, 0.13), origin='0 0', size=pair(dw, 0.1), metadata='name',
                        horizontalAlignment='left', verticalAlignment='top', color='${onBg}', fontPath='${fontBold}',
                        fontSize='${fsMid}', zIndex=40),
                      rating(dx, 0.26), badges(x1, 0.26, 0.04)]
    els += info_chips(dx, 0.315, dw, 0.048, r, ['players', 'year'], text=F['text'], icon=F['icon'])
    els += info_chips(dx, 0.37, dw, 0.048, r, ['genre'], prefix='info2', align='fill', text=F['text'], icon=F['icon'])
    els.append(E('text', 'developer', pos=pair(dx, 0.42), origin='0 0.5', size=pair(dw, 0.044), metadata='developer',
                 horizontalAlignment='left', color='${onBgSoft}', fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40))
    top = max(cy + ch / 2, 0.45) + 0.03
    els.append(E('text', 'description', pos=pair(x0, top), origin='0 0', size=pair(x1 - x0, 0.86 - top),
                 metadata='description', container='true', horizontalAlignment='left', color='${onBgSoft}', fontPath='${fontMain}',
                 fontSize='${fsBlurb}', lineSpacing='1.3', zIndex=40))
    return els


def gl_miximage(r, style):
    F = family(style, r)
    x0, x1 = F['x0'], F['x1']
    mw, mh = x1 - x0, 0.5
    return (F['pre'] + [flist(F),
                        E('image', 'miximage', pos=pair((x0 + x1) / 2, 0.12 + mh / 2), origin='0.5 0.5', maxSize=pair(mw, mh),
                          imageType='miximage', interpolation='linear', zIndex=30)]
            + details(x0, 0.67, mw, blurb=False, text=F['text'], icon=F['icon']))


def bar_info(r, barY, x0, x1, bar='infobar.png', bw=0.84):
    """The info bar: name and rating on top, chips underneath, game count at the right."""
    els = [E('image', 'infoBar', pos=pair(0.5, barY), origin='0.5 0.5', size=pair(bw, 0.15),
             path=f'./assets/schemes/${{schemeId}}/{bar}', interpolation='linear', zIndex=30),
           E('text', 'gameName', pos=pair(x0, barY - 0.032), origin='0 0.5', size=pair(x1 - x0 - 0.12 * 1.78 / r, 0.06),
             metadata='name', horizontalAlignment='left', color='${barText}', fontPath='${fontBold}', fontSize='${fsMid}', zIndex=40),
           rating(x1, barY - 0.032, origin='1 0.5')]
    count_w = 0.17 * 1.78 / r
    els += info_chips(x0, barY + 0.036, x1 - x0 - count_w - 0.01, 0.046, r, ['players', 'year', 'genre'],
                      text='${barText}', icon='${barText}')
    els.append(E('gamelistinfo', 'gamelistInfo', pos=pair(x1, barY + 0.036), origin='1 0.5', size=pair(count_w, 0.046),
                 horizontalAlignment='right', color='${barText}', fontPath='${fontMain}', fontSize='${fsInfo}', zIndex=40))
    return els


def gl_basic(r, style):
    F = family(style, r)
    if style == 'dots':
        return (F['pre'] + [game_list(0.16, 0.13, 0.68, 0.56, small=True, sec=F['sec'])]
                + bar_info(r, 0.785, 0.17, 0.83, bar=F['bar'], bw=0.7))
    return F['pre'] + [game_list(0.08, 0.13, 0.84, 0.56)] + bar_info(r, 0.785, 0.1, 0.9, bar=F['bar'])


def gl_grid_blurb(r, style):
    F = family(style, r)
    ih = 0.12 if style == 'dots' else 0.13
    gx, gw = F['lx'], F['x0'] - 0.035 - F['lx']
    els = F['pre'] + [
        E('grid', 'gameGrid', **grid_geom(gx, gx + gw, 0.13, 0.72, ih, r, sq(0.026, r), 0.026), imageType='${gridImageType}',
          defaultImage='./assets/shared/noart.png', backgroundImage='./assets/schemes/${schemeId}/tile.png',
          selectorImage='./assets/schemes/${schemeId}/tile_sel.png', selectorLayer='middle', imageFit='${gridImageFit}',
          imageRelativeScale='0.72', itemScale='1.22',
          scaleInwards='true', unfocusedItemOpacity='0.92', zIndex=50)]
    x0, x1 = F['x0'], F['x1']
    w = x1 - x0
    els += marquee_panel(style, (x0 + x1) / 2, 0.19, w, 0.12)
    els += details(x0, 0.3, w, text=F['text'], icon=F['icon'])
    return els


def gl_details(r, style):
    F = family(style, r)
    dots = style == 'dots'
    x0, x1 = F['x0'], F['x1']
    w = x1 - x0
    cx = (x0 + x1) / 2
    els = F['pre'] + [flist(F)]
    top = F['top']
    se, fw, h = screen(cx, top, w, 0.32, r, kind='image')
    els += se
    y = top + h + 0.015
    mh = 0.1
    els += marquee_panel(style, cx, y + mh / 2, w, mh)
    y += mh + 0.04
    els += info_chips(x0, y, w, 0.052, r, ['year', 'played', 'genre'], text=F['text'], icon=F['icon'], align='fill')
    y += 0.026 + 0.015
    bb = 0.815
    els.append(E('image', 'blurbBox', pos=pair(x0, y), origin='0 0', size=pair(w, bb - y),
                 path='./assets/schemes/${schemeId}/' + F['box'], interpolation='linear', zIndex=34))
    els.append(E('text', 'description', pos=pair(x0 + 0.018 / r * 1.78, y + 0.02), origin='0 0',
                 size=pair(w - 0.036 / r * 1.78, bb - y - 0.04), metadata='description', container='true',
                 horizontalAlignment='left', color='${onBgSoft}' if dots else '${onBg}',
                 fontPath='${fontMain}', fontSize='${fsBlurb}', lineSpacing='1.3', zIndex=40))
    els.append(rating(x0, 0.85, h=0.045))
    els.append(badges(x1, 0.85, 0.042))
    return els


def sys_split(r, style):
    """Grid + Details system view: system tiles on the left, the selected system with its console facts on the right."""
    dots = style == 'dots'
    gx0, gx1, x0, x1 = (0.15, 0.5, 0.53, 0.86) if dots else (0.06, 0.56, 0.61, 0.94)
    ih = 0.11 if dots else 0.13
    els = []
    if dots:
        els += led_columns(r)
    els.append(E('text', 'topLabel', pos=pair(0.5, 0.07), origin='0.5 0.5', size=pair(0.6, 0.06), text='${langChoose}',
                 horizontalAlignment='center', color='${onBg}', fontPath='${fontMain}', fontSize='${fsMid}', zIndex=40))
    els.append(E('grid', 'systemGrid', **grid_geom(gx0, gx1, 0.14, 0.72, ih, r, sq(0.03, r), 0.03),
                 staticImage='./art/icons/${system.theme}.webp', defaultImage='./art/icons/default.webp',
                 imageInterpolation='linear', imageRelativeScale='0.74', imageFit='contain',
                 backgroundImage='./assets/schemes/${schemeId}/tile.png',
                 selectorImage='./assets/schemes/${schemeId}/tile_sel.png', selectorLayer='middle', itemScale='1.2',
                 scaleInwards='true', unfocusedItemOpacity='0.92', zIndex=50))
    w, cx = x1 - x0, (x0 + x1) / 2
    ih2 = min(0.26, w * r * 0.7)
    if style == 'cube':
        els.append(E('image', 'cubeFrame', pos=pair(cx, 0.3), origin='0.5 0.5', size=pair(ih2 * 1.15 / r, ih2 * 1.15),
                     path='./assets/schemes/${schemeId}/cube.png', interpolation='linear', zIndex=34))
        ih2 *= 0.75
    els.append(E('image', 'bigIcon', pos=pair(cx, 0.3), origin='0.5 0.5', maxSize=pair(ih2 / r, ih2),
                 path='./art/icons/${system.theme}.webp', default='./art/icons/default.webp', interpolation='linear', zIndex=36))
    if dots:
        els.append(E('text', 'systemName', pos=pair(cx, 0.5), origin='0.5 0.5', size=pair(w, 0.1), text='${system.fullName}',
                     letterCase='uppercase', horizontalAlignment='center', verticalAlignment='center', color='${ledColor}',
                     fontPath='${fontDots}', fontSize='${fsDots}', zIndex=40))
    else:
        els.append(E('text', 'systemName', pos=pair(cx, 0.5), origin='0.5 0.5', size=pair(w, 0.1), text='${system.fullName}',
                     horizontalAlignment='center', verticalAlignment='center', color='${onBg}', fontPath='${fontBold}',
                     fontSize='${fsMid}', zIndex=40))
    els.append(E('text', 'gameCount', pos=pair(cx, 0.565), origin='0.5 0.5', size=pair(w, 0.045), systemdata='gamecountGames',
                 horizontalAlignment='center', color='${ledColor}' if dots else '${accentColor}', fontPath='${fontMain}',
                 fontSize='${fsSmall}', zIndex=40))
    ph = min(0.2, w * r / PANEL_AR)
    fe, _ = led_facts(cx, 0.72, ph, r)
    return els + fe


def gl_split(r, style):
    """Grid + Details: box-art tiles on the left; video (or screenshot), the marquee as a divider, then the details."""
    F = family(style, r)
    dots = style == 'dots'
    gx0, gx1, x0, x1 = (0.15, 0.5, 0.53, 0.86) if dots else (0.06, 0.5, 0.55, 0.94)
    ih = 0.12 if dots else 0.14
    els = F['pre'] + [
        E('grid', 'gameGrid', **grid_geom(gx0, gx1, 0.13, 0.73, ih, r, sq(0.026, r), 0.026), imageType='${gridImageType}',
          defaultImage='./assets/shared/noart.png', backgroundImage='./assets/schemes/${schemeId}/tile.png',
          selectorImage='./assets/schemes/${schemeId}/tile_sel.png', selectorLayer='middle', imageFit='${gridImageFit}',
          imageRelativeScale='0.72', itemScale='1.2', scaleInwards='true', unfocusedItemOpacity='0.92', zIndex=50)]
    w, cx = x1 - x0, (x0 + x1) / 2
    top = 0.12
    se, fw, h = screen(cx, top, w, 0.36, r, kind='video')
    els += se
    mh = 0.09
    my = top + h + 0.015 + mh / 2
    els += marquee_panel(style, cx, my, w, mh)
    els += details(x0, my + mh / 2 + 0.04, w, name=False, text=F['text'], icon=F['icon'])
    return els


SYS = {'grid': sys_grid, 'gridInfo': sys_grid_info, 'cube': sys_cube, 'cubeInfo': sys_cube_info,
       'dots': sys_dots, 'dotsInfo': sys_dots_info,
       'gridSplit': lambda r: sys_split(r, 'card'), 'cubeSplit': lambda r: sys_split(r, 'cube'),
       'dotsSplit': lambda r: sys_split(r, 'dots')}
SIG = {'card': gl_grid, 'cube': gl_panel, 'dots': gl_dots}
FAMILIES = [('memoryCard', 'Memory Card', 'card', 'grid', 'Classic'),
            ('cube', 'Cube', 'cube', 'cube', 'Classic'),
            ('dotMatrix', 'Dot Matrix', 'dots', 'dots', 'Classic')]
# The same eleven layouts in every family, ordered simplest to richest. "Classic" is the
# family's signature screen. suffix, label, game-list builder, system view suffix,
# override (trigger, mediaType, fallback suffix). Suffixes (variant IDs) never change.
SHAPES = [
    ('', None, None, '', None),
    ('Info', 'Classic + Console Info', None, 'Info', None),
    ('List', 'List', gl_basic, '', None),
    ('Cover', 'List + Cover', gl_cover, '', ('noMedia', 'cover, 3dbox', 'List')),
    ('Screenshot', 'List + Screenshot', lambda r, st: gl_screen(r, 'image', st), '', None),
    ('Video', 'List + Video', lambda r, st: gl_screen(r, 'video', st), '', ('noVideos', None, 'Screenshot')),
    ('Miximage', 'List + MixImage', gl_miximage, '', ('noMedia', 'miximage', 'List')),
    ('ScreenshotMarquee', 'List + Screenshot + Marquee', gl_shot_marquee, '', None),
    ('Details', 'List + Full Details', gl_details, '', None),
    ('Blurb', 'Grid + Description', gl_grid_blurb, '', None),
    ('Split', 'Grid + Full Details + Console Info', gl_split, 'Split', None),
]
VARIANTS = []
_BUILD = {}
for _fid, _fname, _style, _sysv, _sig in FAMILIES:
    for _suf, _label, _fn, _sysx, _ov in SHAPES:
        VARIANTS.append((_fid + _suf, f'{_fname}: {_label or _sig}', _sysv + _sysx, _style,
                         (_ov[0], _ov[1], _fid + _ov[2]) if _ov else None))
        _BUILD[_fid + _suf] = (_sysv + _sysx, _style, _fn)


def layout(vid, r, view):
    sysv, style, fn = _BUILD[vid]
    CUR['r'] = r
    if view == 'system':
        els = SYS[sysv](r)
    else:
        els = fn(r, style) if fn else SIG[style](r)
    for typ, name, p in els:
        if typ == 'textlist':
            fix_textlist(p, r)
        elif typ == 'text':
            scrollable(name, p)
    return els


def scrollable(name, p):
    """Make text scroll instead of being cut off with '...'. Single-line text gets a horizontal
    container (ES-DE keeps the normal alignment while it fits, and scrolls only when it overflows);
    wrapping blocks (top-aligned) get a vertical container. System names are always one scrolling line."""
    if 'container' in p or name.startswith('arrow') or p.get('metadata') == 'description':
        return
    if name == 'systemName':
        p.pop('lineSpacing', None)
    elif p.get('verticalAlignment') == 'top' and p.get('metadata'):
        p['container'] = 'true'
        p['containerType'] = 'vertical'
        return
    p['container'] = 'true'
    p['containerType'] = 'horizontal'
    p['containerStartDelay'] = '1.5'
    p['containerScrollGap'] = '1.5'


# ---------------------------------------------------------------- XML writing
def element_xml(el, keys=None, ind=12):
    typ, name, p = el
    pad = ' ' * ind
    lines = [f'{pad}<{typ} name="{name}">']
    for k, v in p.items():
        if keys is not None and k not in keys:
            continue
        if ':' in k:
            tag, att = k.split(':')
            attr = {'customBadgeIcon': 'badge'}[tag]
            lines.append(f'{pad}    <{tag} {attr}="{att}">{escape(str(v))}</{tag}>')
        else:
            lines.append(f'{pad}    <{k}>{escape(str(v))}</{k}>')
    lines.append(f'{pad}</{typ}>')
    return '\n'.join(lines)


def help_xml(ind=8):
    pad = ' ' * ind
    icons = os.listdir(f'{OUT}/assets/help')
    custom = '\n'.join(f'{pad}    <customButtonIcon button="{i[:-4]}">./assets/help/{i}</customButtonIcon>' for i in sorted(icons))
    return f'''{pad}<helpsystem name="help">
{pad}    <pos>0.5 0.94</pos>
{pad}    <origin>0.5 0.5</origin>
{pad}    <textColor>${{onBg}}</textColor>
{pad}    <iconColor>FFFFFFFF</iconColor>
{pad}    <fontPath>${{fontMain}}</fontPath>
{pad}    <fontSize>${{fsHelp}}</fontSize>
{pad}    <letterCase>capitalize</letterCase>
{pad}    <entrySpacing>0.016</entrySpacing>
{pad}    <iconTextSpacing>0.005</iconTextSpacing>
{pad}    <entryRelativeScale>1.05</entryRelativeScale>
{custom}
{pad}</helpsystem>'''


def tint_of(s):
    """Scheme tint for the neutral glass frames: the scheme's mid glass colour, lightened."""
    c = s['glass'][1].lstrip('#')
    rgb = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
    return ''.join(f'{int(v + (255 - v) * 0.45):02X}' for v in rgb) + 'FF'


def theme_xml():
    o = []
    w = o.append
    w('<?xml version="1.0" encoding="UTF-8"?>')
    w('<!--\n    Indigo Cube for ES-DE (indigocube-es-de)\n    Inspired by the 2001 console menus: black grid backdrops, glass memory-card tiles, an iridescent glass cube\n'
      '    and LED dot-matrix read-outs. Built on Pocket Pop\'s structure, with system icons from Modern for ES-DE (CC BY-NC-SA 4.0), in six GameCube colourways.\n-->')
    w('<theme>')
    w('    <include>./colors.xml</include>\n')
    d = SCHEMES['indigo']

    def scheme_vars(sid, s, ind):
        p = ' ' * ind
        return '\n'.join(f'{p}<{k}>{v}</{k}>' for k, v in [
            ('schemeId', sid), ('ledColor', s['led'][1:].upper()), ('accentColor', s['accent'][1:].upper()),
            ('onBg', 'FFFFFF'), ('onBgSoft', s['soft'][1:].upper()), ('barText', 'FFFFFF'),
            ('selectorColor', s['led'][1:].upper() + 'E6'), ('selectedText', '0E0A24'),
            ('gridColor', '9A9AB2' + ('50' if sid != 'pearlwhite' else '60')),
            ('frameTint', tint_of(s))])
    w('    <!-- Default values: Indigo. Colour schemes override them. -->')
    w('    <variables>')
    w(scheme_vars('indigo', d, 8))
    w('    </variables>\n')
    for sid in ORDER:
        w(f'    <colorScheme name="{sid}">\n        <variables>')
        w(scheme_vars(sid, SCHEMES[sid], 12))
        w('        </variables>\n    </colorScheme>')
    w('')
    w('    <!-- Font size options: the game lists and description text follow the setting -->')
    for name, (l, ls, b) in {'small': (0.036, 0.032, 0.026), 'medium': (0.042, 0.036, 0.03), 'large': (0.05, 0.042, 0.036)}.items():
        w(f'    <fontSize name="{name}">\n        <variables>\n            <fsList>{l}</fsList>\n            <fsListS>{ls}</fsListS>\n'
          f'            <fsBlurb>{b}</fsBlurb>\n        </variables>\n    </fontSize>')
    w('')
    w('    <!-- NAVIGATION SOUNDS -->\n    <view name="all">')
    for snd in ['systembrowse', 'quicksysselect', 'select', 'back', 'scroll', 'favorite', 'launch']:
        w(f'        <sound name="{snd}"><path>./sounds/{snd}.wav</path></sound>')
    w('    </view>\n')

    # shared chrome (base aspect)
    w('    <!-- SHARED: black grid backdrop, clock, system status and help bar -->')
    w('    <view name="system, gamelist">')
    for el in chrome('both', BASE):
        w(element_xml(el, ind=8))
    w(f'''        <systemstatus name="systemStatus">
            <pos>0.86 0.055</pos>
            <origin>1 0.5</origin>
            <color>FFFFFFFF</color>
            <entries>all</entries>
            <height>0.036</height>
            <entrySpacing>0.008</entrySpacing>
            <fontPath>${{fontMain}}</fontPath>
            <customIcon icon="icon_wifi">./assets/status/wifi.svg</customIcon>
            <customIcon icon="icon_bluetooth">./assets/status/bluetooth.svg</customIcon>
            <customIcon icon="icon_cellular">./assets/status/cellular.svg</customIcon>
            <customIcon icon="icon_battery_charging">./assets/status/battery_charging.svg</customIcon>
            <customIcon icon="icon_battery_full">./assets/status/battery_full.svg</customIcon>
            <customIcon icon="icon_battery_high">./assets/status/battery_high.svg</customIcon>
            <customIcon icon="icon_battery_medium">./assets/status/battery_medium.svg</customIcon>
            <customIcon icon="icon_battery_low">./assets/status/battery_low.svg</customIcon>
            <customIcon icon="icon_battery_critical">./assets/status/battery_critical.svg</customIcon>
        </systemstatus>''')
    w(help_xml())
    w('    </view>')
    w('''    <view name="system">
        <text name="topLabel">
            <pos>0.5 0.07</pos>
            <origin>0.5 0.5</origin>
            <size>0.7 0.06</size>
            <text>Choose a system.</text>
            <horizontalAlignment>center</horizontalAlignment>
            <color>${onBg}</color>
            <fontPath>${fontMain}</fontPath>
            <fontSize>${fsMid}</fontSize>
            <zIndex>40</zIndex>
        </text>
    </view>
''')

    # layouts at the base aspect ratio
    for vid, label, *_ in VARIANTS:
        w(f'    <!-- LAYOUT: {label} -->')
        w(f'    <variant name="{vid}">')
        for view in ('system', 'gamelist'):
            w(f'        <view name="{view}">')
            for el in layout(vid, BASE, view):
                w(element_xml(el))
            w('        </view>')
        w('        <transitions>indigoCube</transitions>')
        w('    </variant>\n')

    # aspect ratio overrides: geometry that differs from the base
    w('    <!-- ASPECT RATIOS (geometry overrides only; generated from the same layout functions) -->')
    for vid, *_ in VARIANTS:
        w(f'    <variant name="{vid}">')
        for an, r in ASPECTS:
            if an == '16:9':
                continue
            blocks = []
            for view in ('system', 'gamelist'):
                base = {(e[0], e[1]): e[2] for e in layout(vid, BASE, view)}
                diffs = []
                for typ, name, p in layout(vid, r, view):
                    bp = base.get((typ, name), {})
                    keys = [k for k in p if k in GEOM and str(p[k]) != str(bp.get(k))]
                    if keys:
                        diffs.append(element_xml((typ, name, p), keys, ind=16))
                if diffs:
                    blocks.append(f'            <view name="{view}">\n' + '\n'.join(diffs) + '\n            </view>')
            if blocks:
                w(f'        <aspectRatio name="{an}">')
                w('\n'.join(blocks))
                w('        </aspectRatio>')
        w('    </variant>')
    # narrow screens: tighter help spacing
    w('''    <aspectRatio name="8:7, 1:1, 5:4">
        <view name="system, gamelist">
            <helpsystem name="help">
                <entrySpacing>0.01</entrySpacing>
                <iconTextSpacing>0.004</iconTextSpacing>
                <fontSize>0.021</fontSize>
                <entryRelativeScale>1.0</entryRelativeScale>
            </helpsystem>
        </view>
    </aspectRatio>''')
    w('</theme>')
    return '\n'.join(o) + '\n'


def capabilities_xml():
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<!-- Theme capabilities for indigocube-es-de -->', '<themeCapabilities>',
         '    <themeName>Indigo Cube</themeName>', '',
         '    <fontSize>medium</fontSize>\n    <fontSize>small</fontSize>\n    <fontSize>large</fontSize>', '',
         '''    <transitions name="indigoCube">
        <label>Indigo Cube</label>
        <selectable>true</selectable>
        <systemToSystem>instant</systemToSystem>
        <systemToGamelist>fade</systemToGamelist>
        <gamelistToGamelist>instant</gamelistToGamelist>
        <gamelistToSystem>fade</gamelistToSystem>
        <startupToSystem>fade</startupToSystem>
        <startupToGamelist>fade</startupToGamelist>
    </transitions>''', '']
    o += [f'    <aspectRatio>{a}</aspectRatio>' for a, _ in ASPECTS] + ['']
    import languages as LANG
    o += [f'    <language>{l}</language>' for l in LANG.ORDER] + ['']
    for sid in ORDER:
        o.append(f'    <colorScheme name="{sid}">\n        <label>{escape(SCHEMES[sid]["label"])}</label>\n    </colorScheme>')
    o.append('')
    for vid, label, _, _, ov in VARIANTS:
        x = f'    <variant name="{vid}">\n        <label>{escape(label)}</label>\n        <selectable>true</selectable>\n'
        if ov:
            x += f'        <override>\n            <trigger>{ov[0]}</trigger>\n'
            if ov[1]:
                x += f'            <mediaType>{ov[1]}</mediaType>\n'
            x += f'            <useVariant>{ov[2]}</useVariant>\n        </override>\n'
        o.append(x + '    </variant>')
    o.append('</themeCapabilities>')
    return '\n'.join(o) + '\n'


def colors_xml():
    return '''<?xml version="1.0" encoding="UTF-8"?>
<theme>
    <variables>
        <!-- Artwork shown in the Memory Card game grid (the first type found is shown).
             Valid types: cover, backcover, 3dbox, physicalmedia, marquee, screenshot, titlescreen, miximage, fanart. -->
        <gridImageType>cover</gridImageType>
        <!-- How artwork sits in each glass tile: cover (fills the tile, trimming the edges of non-square art),
             contain (whole picture, with space around it) or fill (stretched). -->
        <gridImageFit>cover</gridImageFit>

        <!-- Fonts: Indigo Cube Sans (rounded, wide) for text and Indigo Cube Dots for the LED read-outs.
             Both are original fonts drawn for this theme. -->
        <fontMain>./assets/fonts/IndigoCube.ttf</fontMain>
        <fontBold>./assets/fonts/IndigoCubeBold.ttf</fontBold>
        <fontDots>./assets/fonts/IndigoCubeDots.ttf</fontDots>
        <fsSmall>0.03</fsSmall>
        <fsMid>0.04</fsMid>
        <fsBig>0.05</fsBig>
        <fsHuge>0.065</fsHuge>
        <fsDots>0.06</fsDots>
        <fsDotsBig>0.075</fsDotsBig>
        <fsInfo>0.027</fsInfo>
        <fsHelp>0.024</fsHelp>
        <!-- fsList, fsListS and fsBlurb are set by the font size option in theme.xml -->
    </variables>
</theme>
'''


# Built-in collections that ES-DE names in lower case, with the title the theme shows for them
COLLECTION_TITLES = {'auto-allgames': '${langAllgames}', 'auto-favorites': '${langFavorites}',
                     'auto-lastplayed': '${langLastplayed}', 'custom-collections': '${langCollections}'}


def collection_xml(title):
    """Override every text element that shows the system name, in every layout, for one collection."""
    o = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<!-- Loaded only for this collection (theme.xml includes ./collections/${{system.theme}}.xml). -->', '<theme>']
    for vid, *_ in VARIANTS:
        blocks = []
        for view in ('system', 'gamelist'):
            names = [n for t, n, p in layout(vid, BASE, view) if t == 'text' and p.get('text') == '${system.fullName}']
            if names:
                blocks.append(f'        <view name="{view}">\n' + '\n'.join(
                    f'            <text name="{n}">\n                <text>{escape(title)}</text>\n            </text>' for n in names)
                    + '\n        </view>')
        if blocks:
            o.append(f'    <variant name="{vid}">\n' + '\n'.join(blocks) + '\n    </variant>')
    o.append('</theme>')
    return '\n'.join(o) + '\n'


def shape_xml(a, kind='screen'):
    """Overrides the screenshot/video size (kind 'screen') or the cover size and position (kind 'case') in every
    layout and aspect ratio, for systems whose frame or case has shape a."""
    key, names, props = {'screen': ('frame_a', ('screenImage', 'screenVideo'), ('maxSize', 'imageMaxSize')),
                         'case': ('case_a', ('cover', 'coverCase', 'coverCaseBack'), ('pos', 'maxSize'))}[kind]

    def media(vid, r):
        CUR[key] = a
        try:
            return [(t, n, {k: p[k] for k in props if k in p})
                    for t, n, p in layout(vid, r, 'gamelist') if n in names]
        finally:
            CUR.pop(key, None)
    o = ['<?xml version="1.0" encoding="UTF-8"?>', f'<!-- {kind} media size for systems with a {a:.4f}:1 {kind} -->', '<theme>']
    for vid, *_ in VARIANTS:
        base = media(vid, BASE)
        if not base:
            continue
        o.append(f'    <variant name="{vid}">\n        <view name="gamelist">')
        o += [element_xml(e, ind=12) for e in base]
        o.append('        </view>')
        for an, r in ASPECTS:
            if an == '16:9':
                continue
            o.append(f'        <aspectRatio name="{an}">\n            <view name="gamelist">')
            o += [element_xml(e, ind=16) for e in media(vid, r)]
            o.append('            </view>\n        </aspectRatio>')
        o.append('    </variant>')
    o.append('</theme>')
    return '\n'.join(o) + '\n'


MAIN_XML = '''<?xml version="1.0" encoding="UTF-8"?>
<!--
    Indigo Cube for ES-DE (indigocube-es-de)
    The layouts are in layouts.xml. For ES-DE's built-in collections (all games, favourites, last played) a small file
    in ./collections/ is loaded afterwards to show their names with capitals; other systems have no such file and the
    include is skipped.
-->
<theme>
    <include>./languages.xml</include>
    <include>./layouts.xml</include>
    <include>./collections/${system.theme}.xml</include>
    <include>./screens/${system.theme}.xml</include>
</theme>
'''


if __name__ == '__main__':
    open(f'{OUT}/layouts.xml', 'w').write(theme_xml())
    open(f'{OUT}/theme.xml', 'w').write(MAIN_XML)
    import shutil
    import subprocess
    shutil.rmtree(f'{OUT}/screens', ignore_errors=True)
    os.makedirs(f'{OUT}/screens/shapes', exist_ok=True)
    incs = {}
    for kind, script, default in (('screen', 'frames.py', 16 / 9), ('case', 'cases.py', CASE_DEFAULT)):
        rows = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), script), OUT, '--shapes'],
                              capture_output=True, text=True, check=True).stdout.split()
        done = set()
        for sysname, a in zip(rows[::2], rows[1::2]):
            a = float(a)
            if abs(a - default) < 1e-3:
                continue                # the layouts' own sizes are for the default frame / case
            key = f'{kind}_{a:.4f}'.replace('.', '_')
            if key not in done:
                open(f'{OUT}/screens/shapes/{key}.xml', 'w').write(shape_xml(a, kind))
                done.add(key)
            incs.setdefault(sysname, []).append(key)
    for sysname, keys in incs.items():
        open(f'{OUT}/screens/{sysname}.xml', 'w').write(
            '<?xml version="1.0" encoding="UTF-8"?>\n<theme>\n'
            + ''.join(f'    <include>./shapes/{k}.xml</include>\n' for k in keys) + '</theme>\n')
    os.makedirs(f'{OUT}/collections', exist_ok=True)
    for cid, title in COLLECTION_TITLES.items():
        open(f'{OUT}/collections/{cid}.xml', 'w').write(collection_xml(title))
    open(f'{OUT}/capabilities.xml', 'w').write(capabilities_xml())
    import languages as LANG
    open(f'{OUT}/languages.xml', 'w').write(LANG.languages_xml())
    open(f'{OUT}/colors.xml', 'w').write(colors_xml())
    print('ok')
