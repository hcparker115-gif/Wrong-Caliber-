# Outfit maps, sized for the game: color and normal up to 4096, roughness and metal together at 2048, paint at 1024.
import os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; O = B + 'Intermediate/PackedHero/'; os.makedirs(O, exist_ok=True)
def out(n, make):
    p = f'{O}T_HR_{n}.png'
    if not os.path.exists(p): make().save(p)
def fit(p, mode, n): i = Image.open(p).convert(mode); return i if i.width <= n else i.resize((n, n), Image.LANCZOS)
for a in ('Drill', 'Forge', 'Head', 'Leather', 'Loader', 'Watch', 'Yard'):
    s = f'{B}Art/ExportHero3/Maps/{a}/T_{a}_'; g = 4096 if a in ('Drill', 'Head', 'Yard') else 2048
    out(a + '_BaseColor', lambda: fit(s + 'BaseColor.png', 'RGB', g)); out(a + '_Normal', lambda: fit(s + 'Normal.png', 'RGB', g)); out(a + '_Paint', lambda: fit(s + 'Paint.png', 'RGB', 1024))
    out(a + '_RM', lambda: Image.merge('RGB', (fit(s + 'Roughness.png', 'L', 2048), fit(s + 'Metallic.png', 'L', 2048), Image.new('L', (min(2048, Image.open(s + 'Metallic.png').width),) * 2, 0))))
out('Fibre_Normal', lambda: Image.open(B + 'Art/ExportHero3/Maps/Detail/T_Fibre_Normal.png').convert('RGB'))
