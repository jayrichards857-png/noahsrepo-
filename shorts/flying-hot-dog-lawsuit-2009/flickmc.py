# Movement-aware flicker scan. A patch counts as flicker only if it cannot be found (within 24 px) in the frame before NOR the frame after,
# while those two frames agree with each other there. Flapping wings and passing objects drop out; popping and surfaces fighting stay.
# python3 flickmc.py [first last]      P=processes
import numpy as np, sys, os
from PIL import Image
from multiprocessing import Pool
from flick import SKIP
SH = [(y, x) for y in range(-6, 7, 2) for x in range(-6, 7, 2)] + [(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1) if y or x]; W = 10
def load(i):
    a = np.asarray(Image.open(f'frames/{i:05d}.jpg').convert('L').resize((270, 480), Image.BOX), np.float32).copy(); a[325:378] = 0; return a
def box(d): return d.reshape(48, W, 27, W).mean((1, 3))
def match(a, b):   # smallest mean difference between each patch of a and any nearby shift of b
    return np.min([box(np.abs(a - np.roll(b, s, (0, 1)))) for s in SH], 0)
def run(r):
    out = []; a, b = r; p, c = load(a - 1), load(a)
    for i in range(a, b):
        n = load(i + 1); t = (i - 1) / 30
        if min(abs(t - q) for q in SKIP) > 0.07:
            s = np.minimum(match(c, p), match(c, n)) - match(p, n); s[0] = s[-1] = 0; s[:, 0] = s[:, -1] = 0; k = np.unravel_index(s.argmax(), s.shape); out.append((float(s.max()), t, int(k[1] * W * 4 + 20), int(k[0] * W * 4 + 20), int((s > 6).sum())))
        p, c = c, n
    return out
if __name__ == '__main__':
    N = len([f for f in os.listdir('frames') if f.endswith('.jpg')]); a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (2, N - 1)
    with Pool(int(os.environ.get('P', 4))) as p: L = sum(p.map(run, [(i, min(i + 40, b)) for i in range(a, b, 40)], 1), [])
    L.sort(reverse=True); print('patches seen in one frame only (0-255):'); seen = []; [(seen.append(t), print(f'  {v:5.1f} at t={t:5.2f}  x={x} y={y}  patches>6: {n}')) for v, t, x, y, n in L if len(seen) < 24 and all(abs(t - q) > 0.4 for q in seen)]
