"""Check theme.xml against ES-DE's own element map (ThemeData.cpp) and value rules."""
import re, sys, os, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from schemes import ORDER
T = sys.argv[1]
src = open('/tmp/esde/es-core/src/ThemeData.cpp').read()
start = src.index('sElementMap')
blk = src[start:src.index('};', src.index('{"helpsystem"', start)) + 2]
elems = {m.group(1): dict(re.findall(r'\{"(\w+)",\s*(\w+)\}', m.group(2)))
         for m in re.finditer(r'\{"(\w+)",\s*\{((?:\s*\{"\w+",\s*\w+\},?)+)\s*\}\}', blk)}
main = ET.parse(f'{T}/theme.xml').getroot()
root = ET.parse(f'{T}/layouts.xml').getroot() if os.path.exists(f'{T}/layouts.xml') else main
import glob
extra = [ET.parse(f).getroot() for f in glob.glob(f'{T}/collections/*.xml') + glob.glob(f'{T}/screens/**/*.xml', recursive=True)]
for inc in main.iter('include'):
    if '${' not in inc.text and not os.path.exists(os.path.join(T, inc.text)):
        print('missing include', inc.text)
colors = ET.parse(f'{T}/colors.xml').getroot()
caps = ET.parse(f'{T}/capabilities.xml').getroot()
# Allowed values for enumerated properties, taken from the ES-DE source (ES-DE logs a warning otherwise)
_HA, _VA, _GR = {'left', 'center', 'right'}, {'top', 'center', 'bottom'}, {'horizontal', 'vertical'}
ENUMS = {('image', 'tileHorizontalAlignment'): {'left', 'right'},
         ('image', 'tileVerticalAlignment'): {'top', 'bottom'},
         ('*', 'horizontalAlignment'): _HA, ('*', 'verticalAlignment'): _VA,
         ('*', 'interpolation'): {'linear', 'nearest'}, ('*', 'imageInterpolation'): {'linear', 'nearest'},
         ('*', 'letterCase'): {'none', 'uppercase', 'lowercase', 'capitalize'},
         ('*', 'imageFit'): {'contain', 'fill', 'cover'}, ('*', 'selectorLayer'): {'top', 'middle', 'bottom'},
         ('carousel', 'type'): {'horizontal', 'vertical', 'horizontalWheel', 'verticalWheel'},
         ('*', 'gradientType'): _GR, ('*', 'backgroundGradientType'): _GR, ('*', 'imageGradientType'): _GR,
         ('*', 'stationary'): {'never', 'always', 'withinView', 'betweenViews'},
         ('*', 'direction'): {'row', 'column'}, ('text', 'containerType'): {'horizontal', 'vertical'}}
errs = []
base = {e.tag: e.text for v in colors.iter('variables') for e in v}
base.update({e.tag: e.text for e in root.find('variables')})
if os.path.exists(f'{T}/languages.xml'):
    lroot = ET.parse(f'{T}/languages.xml').getroot()
    base.update({e.tag: e.text for e in lroot.find('variables')})
    declared = {l.text for l in caps.iter('language')}
    for lang in lroot.findall('language'):
        if lang.get('name') not in declared:
            print('language not declared in capabilities:', lang.get('name'))
        missing = set(base) & {e.tag for e in lroot.find('variables')} - {e.tag for e in lang.find('variables')}
        if missing:
            print('language', lang.get('name'), 'missing', missing)
    if 'en_US' not in declared:
        print('en_US must be declared')
fs = {e.tag: e.text for e in root.find("fontSize[@name='medium']/variables")}
for sid in ORDER:
    env = dict(base); env.update(fs)
    env.update({e.tag: e.text for e in root.find(f"colorScheme[@name='{sid}']/variables")})
    sub = lambda v: re.sub(r'\$\{(\w+)\}', lambda m: env.get(m.group(1), m.group(0)), v or '')
    for el in [e for rt in [root] + extra for e in rt.iter()]:
        if el.tag not in elems:
            continue
        if not el.get('name') and not (el.tag == 'text' and len(el) == 0):
            errs.append(f'{el.tag} missing name')
        for ch in el:
            typ = elems[el.tag].get(ch.tag)
            v = sub(ch.text).strip()
            if typ is None:
                errs.append(f'unknown property {el.tag}.{ch.tag}'); continue
            if v == '':
                errs.append(f'empty {el.tag}.{ch.tag}')
            if '${' in v and 'system.' not in v and 'theme.' not in v:
                errs.append(f'unresolved {el.tag}.{ch.tag} = {v}')
            if typ == 'COLOR' and not re.fullmatch(r'[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8}', v):
                errs.append(f'bad colour {el.tag}.{ch.tag} = {v} ({sid})')
            if typ == 'NORMALIZED_PAIR' and len(v.split()) != 2:
                errs.append(f'bad pair {el.tag}.{ch.tag} = {v}')
            if typ == 'FLOAT':
                try: float(v)
                except ValueError: errs.append(f'bad float {el.tag}.{ch.tag} = {v}')
            if typ == 'BOOLEAN' and v not in ('true', 'false'):
                errs.append(f'bad bool {el.tag}.{ch.tag} = {v}')
            ok = ENUMS.get((el.tag, ch.tag)) or ENUMS.get(('*', ch.tag))
            if ok and v not in ok:
                errs.append(f'bad value {el.tag}.{ch.tag} = {v} (allowed: {", ".join(sorted(ok))})')
    sub = None
# names declared in capabilities
declared = {t: {e.get('name') for e in caps.iter(t)} for t in ('variant', 'colorScheme', 'transitions')}
declared['fontSize'] = {e.text for e in caps.iter('fontSize')}
declared['aspectRatio'] = {e.text for e in caps.iter('aspectRatio')}
for tag in ('variant', 'colorScheme', 'fontSize', 'aspectRatio'):
    for e in [x for rt in [root] + extra for x in rt.iter(tag)]:
        for n in re.split(r'[,\s]+', e.get('name', '').strip()):
            if n and n != 'all' and n not in declared[tag]:
                errs.append(f'<{tag}> "{n}" not declared in capabilities.xml')
for e in root.iter('transitions'):
    if e.text not in declared['transitions']:
        errs.append(f'transitions {e.text} not declared')
for v in root.iter('view'):
    for n in re.split(r'[,\s]+', v.get('name')):
        if n not in ('system', 'gamelist', 'all'):
            errs.append(f'bad view {n}')
print('\n'.join(sorted(set(errs))) or 'no problems found')
# overrides must point at declared variants and valid media types
MEDIA = {'miximage', 'marquee', 'screenshot', 'titlescreen', 'cover', 'backcover', '3dbox', 'physicalmedia', 'fanart', 'video'}
vnames = {e.get('name') for e in caps.iter('variant')}
oerrs = []
for v in caps.iter('variant'):
    for ov in v.iter('override'):
        if ov.findtext('trigger') not in ('noVideos', 'noMedia'): oerrs.append(f'bad trigger in {v.get("name")}')
        if ov.findtext('useVariant') not in vnames: oerrs.append(f'useVariant {ov.findtext("useVariant")} undeclared')
        for m in (ov.findtext('mediaType') or '').replace(' ', '').split(','):
            if m and m not in MEDIA: oerrs.append(f'bad mediaType {m}')
    if not root.findall(f".//variant[@name='{v.get('name')}']") and not any(v.get('name') in re.split(r'[,\s]+', x.get('name')) for x in root.iter('variant')):
        oerrs.append(f'variant {v.get("name")} declared but never defined')
print('\n'.join(oerrs) or 'overrides ok')
