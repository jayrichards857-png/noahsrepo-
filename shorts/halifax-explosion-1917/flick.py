# Local flicker scan: a spot that jumps for one frame and jumps back (z-fighting, popping) has a large second difference
# while ordinary motion does not. Works on 8 px blocks so film grain averages out.  python3 flick.py [first last]
import numpy as np, sys, os
from PIL import Image
from multiprocessing import Pool
SKIP = [2.35, 4.2, 6.5, 9.1, 10.5, 12.7, 14.35, 17.0, 18.7, 20.7, 22.5, 24.4, 26.35, 27.7, 29.35, 30.7, 32.0, 33.9, 36.5, 38.5, 40.3, 42.2, 44.15, 46.2, 47.55, 49.4, 51.9, 54.6, 57.55, 59.05]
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
