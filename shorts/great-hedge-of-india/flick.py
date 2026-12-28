# Local flicker scan: a spot that jumps for one frame and jumps back (z-fighting, popping) has a large second difference
# while ordinary motion does not. Works on 8 px blocks so film grain averages out.  python3 flick.py [first last]
import numpy as np, sys, os
from PIL import Image
from multiprocessing import Pool
SKIP = [2.4, 4.12, 5.2, 6.32, 8.6, 10.78, 13.05, 15.25, 17.85, 19.88, 21.95, 24.9, 27.2, 28.98, 30.68, 32.75, 34.25, 35.38, 37.18, 38.95, 40.72, 42.95, 39.42, 39.6]
def load(i):
    a = np.asarray(Image.open(f'frames/{i:05d}.jpg').convert('L').resize((270, 480), Image.BOX), np.float32); return a.reshape(240, 2, 135, 2).mean((1, 3))
def run(r):
    out = []; a, b = r; p = [load(a - 1), load(a)]
    for i in range(a, b):
        n = load(i + 1); t = (i - 1) / 30; d1 = p[1] - p[0]; d2 = n - p[1]; s = np.where(d1 * d2 < 0, np.minimum(np.abs(d1), np.abs(d2)), 0); p = [p[1], n]
        if min(abs(t - c) for c in SKIP) < 0.1: continue
        k = np.unravel_index(s.argmax(), s.shape); out.append((float(s.max()), t, int(k[1] * 8), int(k[0] * 8), int((s > 12).sum())))
    return out
if __name__ == '__main__':
    N = len([f for f in os.listdir('frames') if f.endswith('.jpg')]); a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (2, N - 1); st = 60
    with Pool(int(os.environ.get('P', 4))) as p: L = sum(p.map(run, [(i, min(i + st, b)) for i in range(a, b, st)]), [])
    L.sort(reverse=True); print('worst one-frame reversals (0-255):'); [print(f'  {v:5.1f} at t={t:5.2f}  x={x} y={y}  blocks>12: {n}') for v, t, x, y, n in L[:25]]
