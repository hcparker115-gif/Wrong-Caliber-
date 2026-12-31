# Packs each Roughness/Metallic pair into one image (red roughness, green metallic). Only redoes changed ones.
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
out = os.path.join(root, 'Intermediate', 'Packed'); os.makedirs(out, exist_ok=True)


def one(r):
    base = os.path.basename(r)[2:-len('_Roughness.png')]; m = r.replace('_Roughness.png', '_Metallic.png'); o = os.path.join(out, f'T_{base}_RM.png')
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(r): return 0
    R = Image.open(r); R = R.point(lambda v: v / 256).convert('L') if R.mode.startswith('I') else R.convert('L')
    if os.path.exists(m):
        M = Image.open(m); M = M.point(lambda v: v / 256).convert('L') if M.mode.startswith('I') else M.convert('L'); M = M.resize(R.size)
    else: M = Image.new('L', R.size, 0)
    Image.merge('RGB', (R, M, Image.new('L', R.size, 0))).save(o, compress_level=1); return 1


m = os.path.join(root, 'Art', 'match.txt'); match = set(open(m).read().split()) if os.path.exists(m) else set()
files = [f for f in glob.glob(os.path.join(root, 'Art', 'Export', '**', 'T_*_Roughness.png'), recursive=True) if os.path.basename(os.path.dirname(f)) not in match]
files += [os.path.join(root, 'Art', 'ExportMatch', n, f'T_{n}_Roughness.png') for n in sorted(match)]
files += [f for k in ('ExportGuns18', 'ExportFinale') for f in glob.glob(os.path.join(root, 'Art', k, '*', 'T_*_Roughness.png'))]
with ThreadPoolExecutor(6) as ex: print('packed', sum(ex.map(one, files)), 'of', len(files))
