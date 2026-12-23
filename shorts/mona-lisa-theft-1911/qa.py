# Frame-to-frame difference scan: flags sudden jumps (pops, teleports, flicker) that are not at shot changes.
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob('frames/*.jpg')); print(len(files), 'frames')
CUTS = [2.98, 3.3, 3.8, 4.95, 6.3, 8.4, 10.95, 11.62, 12.7, 13.95, 15.5, 17.4, 19.15, 20.7, 22.7, 24.85, 27.2, 29.35, 30.42, 31.6, 33.6, 35.3, 36.62, 37.65, 40.1, 42.9, 43.55, 44.3]   # shot changes, the glance round the gallery, flash powder
prev = None; d = []
for f in files:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    d.append(np.abs(a - prev).mean() if prev is not None else 0); prev = a
d = np.array(d); med = np.median(d[1:])
print(f'median diff {med:.2f}, p99 {np.percentile(d, 99):.2f}')
for i in np.argsort(d)[::-1][:25]:
    t = i / 30; near = min(abs(t - c) for c in CUTS)
    print(f'frame {i+1:5d}  t={t:6.2f}  diff {d[i]:6.2f}  {"(shot change)" if near < 0.4 else "<-- check"}')
