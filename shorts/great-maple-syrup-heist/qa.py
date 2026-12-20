# Frame-to-frame difference scan: flags sudden jumps (pops, teleports, flicker) that are not at shot changes.
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob('frames/*.jpg')); print(len(files), 'frames')
CUTS = [3.25, 5.85, 8.15, 11.45, 14.25, 17.4, 19.75, 22.4, 24.7, 26.5, 31.15, 33.8, 37.0, 40.35, 45.4, 48.1]   # shot changes
prev = None; d = []
for f in files:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    d.append(np.abs(a - prev).mean() if prev is not None else 0); prev = a
d = np.array(d); med = np.median(d[1:])
print(f'median diff {med:.2f}, p99 {np.percentile(d, 99):.2f}')
for i in np.argsort(d)[::-1][:25]:
    t = i / 30; near = min(abs(t - c) for c in CUTS)
    print(f'frame {i+1:5d}  t={t:6.2f}  diff {d[i]:6.2f}  {"(shot change)" if near < 0.4 else "<-- check"}')
