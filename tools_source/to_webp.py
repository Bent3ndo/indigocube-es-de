"""Convert the theme's large image folders to WebP (ES-DE reads WebP natively) and delete the PNGs."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/indigo_build/theme2/indigocube-es-de'
# folder, lossless?, quality
JOBS = [('art/icons', False, 90), ('art/frames', True, 100), ('art/frames/back', True, 100), ('assets/sysinfo', True, 100)]


def conv(args):
    path, lossless, q = args
    im = Image.open(path).convert('RGBA')
    im.save(path[:-4] + '.webp', 'WEBP', lossless=lossless, quality=q, method=6, exact=False)
    os.remove(path)


if __name__ == '__main__':
    work = [(os.path.join(ROOT, d, f), ll, q) for d, ll, q in JOBS for f in os.listdir(os.path.join(ROOT, d)) if f.endswith('.png')]
    with ProcessPoolExecutor() as ex:
        list(ex.map(conv, work, chunksize=8))
    print('converted', len(work))
