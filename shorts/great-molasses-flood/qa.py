# Frame-to-frame difference scan: flags sudden jumps (pops, teleports, flicker) that are not at shot changes.
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob('frames/*.jpg')); print(len(files), 'frames')
CUTS = [2.5, 5.8, 8.3, 10.35, 12.75, 16.0, 17.6, 21.1, 23.2, 25.3, 26.6, 28.2, 31.25, 33.3, 37.3, 41.75, 45.85]   # shot changes
prev = None; d = []
for f in files:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    d.append(np.abs(a - prev).mean() if prev is not None else 0); prev = a
d = np.array(d); med = np.median(d[1:])
print(f'median diff {med:.2f}, p99 {np.percentile(d, 99):.2f}')
for i in np.argsort(d)[::-1][:25]:
    t = i / 30; near = min(abs(t - c) for c in CUTS)
    print(f'frame {i+1:5d}  t={t:6.2f}  diff {d[i]:6.2f}  {"(shot change)" if near < 0.4 else "<-- check"}')
