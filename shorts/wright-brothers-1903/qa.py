# Frame-to-frame difference scan: flags sudden jumps (pops, teleports, flicker) that are not at shot changes.
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob('frames/*.jpg')); print(len(files), 'frames')
CUTS = [2.5, 4.85, 7.65, 10.35, 12.0, 15.1, 16.95, 18.0, 20.1, 22.4, 24.55, 26.2, 27.12, 28.2, 30.1, 31.65, 32.27, 33.05, 34.95, 36.35, 37.3, 38.25, 39.0, 41.3, 44.75, 46.5]   # shot changes
prev = None; d = []
for f in files:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    d.append(np.abs(a - prev).mean() if prev is not None else 0); prev = a
d = np.array(d); med = np.median(d[1:])
print(f'median diff {med:.2f}, p99 {np.percentile(d, 99):.2f}')
for i in [i for i in np.argsort(d)[::-1] ][:32]:
    t = i / 30; near = min(abs(t - c) for c in CUTS)
    print(f'frame {i+1:5d}  t={t:6.2f}  diff {d[i]:6.2f}  {"(shot change)" if near < 0.4 else "<-- check"}')
