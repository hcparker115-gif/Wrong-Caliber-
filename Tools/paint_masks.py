# What the player's paint may touch. One mask per ship part: red = body paint, green = trim, blue = panels. Everything else
# (rust, bare steel, rubber, stripes, caliber plates, lamps, glass) stays black and keeps its own color.
# New art brings its own T_<name>_Paint.png; for the older parts the mask is found from the three house colors.
# Also writes the color each mask was measured against, so that dirt and fading carry over to whatever color is picked.
import glob, json, os, re, sys
import cv2, numpy as np
cv2.setNumThreads(4)
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); out = os.path.join(root, 'Intermediate', 'Packed'); os.makedirs(out, exist_ok=True)
SHIP = re.compile(r'(BW\d?_|BT_|City_|SV_|UP_|WK_|TK_|DR_|GN_|F[NLPGW]_|Cart_Body|Cart_Steer)'); NOT = re.compile(r'.*(_Lens|_Glass|Blur|_Surface\w*|_Window|_Fill|BigSkiff.*|PostBox|ToolRoll|PacketFlag|BlankingPlate)$'); SIGN = re.compile(r'(UP_|WK_|SV_|BW_Board)')      # cream on these is lettering
FACTORY = {'main': (.031, .155, .150), 'trim': (.604, .258, .011), 'panel': (.72, .66, .44)}


def lin(a): a = a.astype(np.float32) / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)


def find(path, name):
    a = cv2.imread(path)[:, :, ::-1]; a = cv2.resize(a, (1024, 1024), interpolation=cv2.INTER_AREA) if a.shape[0] > 1024 else a
    n = a.shape[0]; own = path.replace('_BaseColor', '_Paint')
    if os.path.exists(own):
        m = cv2.imread(own)[:, :, ::-1]; m = cv2.resize(m, (n, n), interpolation=cv2.INTER_AREA)
    else:
        b = cv2.bilateralFilter(a, 7, 30, 5); h = cv2.cvtColor(b.astype(np.float32) / 255, cv2.COLOR_RGB2HSV); H, S, V = h[..., 0], h[..., 1], h[..., 2]
        main = (H > 145) & (H < 192) & (S > .28) & (V > .10) & (V < np.where(H > 178, .50, .70)); trim = (H > 28) & (H < 47) & (S > .76) & (V > .30); pan = (H > 36) & (H < 62) & (S > .12) & (S < .42) & (V > .50)
        if SIGN.match(name): pan[:] = False
        near = lambda x, k: cv2.blur(x.astype(np.float32), (k, k), borderType=cv2.BORDER_REFLECT)
        big = n // 24 | 1; wide = n // 9 | 1; mean = lambda x, v: near(np.where(x, v, 0), wide) / (near(x, wide) + 1e-4); bright, full = mean(trim, V), mean(trim, S)
        trim &= (bright < .915) & (full > .785) & (near(trim, big) > .3)
        # Stripes are the same yellow with black between: leave them.
        dark = near(V < .2, big); trim &= dark < .22
        main &= (near(main, big) > .3) & (mean((H > 145) & (H < 192) & (S > .28), V) < .66); pan &= near(pan, big) > .4
        # The last thin rim of old color round every chip, or it shows through.
        r = cv2.cvtColor(a.astype(np.float32) / 255, cv2.COLOR_RGB2HSV); rim = cv2.dilate(main.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; main |= rim & (r[..., 0] > 135) & (r[..., 0] < 200) & (r[..., 1] > .12)
        m = np.dstack([cv2.GaussianBlur(x.astype(np.uint8) * 255, (3, 3), 0) for x in (main, trim, pan)])
    L = lin(a); ref = {}
    for i, k in enumerate(FACTORY): q = m[..., i] > 200; ref[k] = [round(float(v), 4) for v in (np.median(L[q], 0) if q.sum() > 200 else FACTORY[k])]
    return a, m, ref


mt = os.path.join(root, 'Art', 'match.txt'); MATCH = set(open(mt).read().split()) if os.path.exists(mt) else set()


def parts():
    for d in ('Art/ExportMatch', 'Art/Export', 'Art/ExportGuns18', 'Art/ExportFinale'):
        for f in sorted(glob.glob(os.path.join(root, d, '*', 'T_*_BaseColor.png'))):
            n = os.path.basename(f)[2:-len('_BaseColor.png')]
            if SHIP.match(n) and not NOT.match(n) and (d.endswith(('Guns18', 'Finale')) or (n in MATCH) == (d == 'Art/ExportMatch')): yield n, f


if __name__ == '__main__':
    js = os.path.join(out, 'paint.json'); refs = json.load(open(js)) if os.path.exists(js) else {}; done = 0
    for n, f in parts():
        o = os.path.join(out, f'T_{n}_Paint.png'); own = f.replace('_BaseColor', '_Paint')
        if n in refs and (refs[n] is None or os.path.exists(o) and os.path.getmtime(o) > max(os.path.getmtime(f), os.path.getmtime(__file__), os.path.getmtime(own) if os.path.exists(own) else 0)): continue
        a, m, r = find(f, n); done += 1
        if (m > 128).mean() * 3 < .004: refs[n] = None; continue
        cv2.imwrite(o, m[:, :, ::-1]); refs[n] = r
    json.dump(refs, open(js, 'w'), indent=0); print('paint masks', done, 'made,', sum(v is not None for v in refs.values()), 'parts take paint')
