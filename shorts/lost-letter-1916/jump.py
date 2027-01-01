# Finds sudden jumps: a patch that changes a lot between two frames although it was still just before and is still just after.
# Shot changes are left out, and so are the counters and captions.   python3 jump.py [P=processes]
import os, numpy as np
from PIL import Image
from multiprocessing import Pool
from flick import SKIP
W = 10; load = lambda i: np.asarray(Image.open(f'frames/{i:05d}.jpg').convert('L').resize((270, 480), Image.BOX), np.float32); box = lambda d: d.reshape(48, W, 27, W).mean((1, 3))
def run(r):
    out = []; F = [load(i) for i in range(r[0] - 2, r[0] + 1)]; D = [box(np.abs(F[1] - F[0])), box(np.abs(F[2] - F[1]))]
    for i in range(r[0], r[1]):   # D[1] is the change into frame i
        F = [F[-1], load(i + 1)]; D.append(box(np.abs(F[1] - F[0]))); t = (i - 1) / 30
        if min(abs(t - q) for q in SKIP) > 0.09:
            s = D[1] - 2.0 * np.maximum(D[0], D[2]); s[:9] = 0 if t < 3.4 or 4.5 < t < 6.3 or 17 < t < 19 or 25.6 < t < 28 or 31.9 < t < 38.2 or t > 55.6 else s[:9]; s[31:43] = 0; k = np.unravel_index(s.argmax(), s.shape); out.append((float(s.max()), t, int(k[1] * 40 + 20), int(k[0] * 40 + 20), int((s > 8).sum())))
        D = D[1:]
    return out
if __name__ == '__main__':
    N = len([f for f in os.listdir('frames') if f.endswith('.jpg')])
    with Pool(int(os.environ.get('P', 2))) as p: L = sum(p.map(run, [(i, min(i + 60, N - 1)) for i in range(3, N - 1, 60)], 1), [])
    L.sort(reverse=True); print('sudden jumps (0-255):'); [print(f'  {v:5.1f} at t={t:5.2f}  x={x} y={y}  patches>8: {n}') for v, t, x, y, n in L[:int(os.environ.get("TOP", 18))]]
