# Frame-to-frame difference scan: flags sudden jumps (pops, teleports, flicker) that are not at shot changes.
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob('frames/*.jpg')); print(len(files), 'frames')
CUTS = [4.26, 6.24, 8.3, 10.2, 13.66, 15.1, 18.52, 21.3, 22.9, 24.42, 26.7, 29.56, 31.1, 32.72, 33.96, 34.96, 35.62, 36.38, 37.54, 38.86, 40.16, 42.7, 44.04, 47.2, 49.8, 51.84, 52.92, 53.86, 57.55]   # shot changes
prev = None; d = []
for f in files:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    d.append(np.abs(a - prev).mean() if prev is not None else 0); prev = a
d = np.array(d); med = np.median(d[1:])
print(f'median diff {med:.2f}, p99 {np.percentile(d, 99):.2f}')
for i in [i for i in np.argsort(d)[::-1] ][:32]:
    t = i / 30; near = min(abs(t - c) for c in CUTS)
    print(f'frame {i+1:5d}  t={t:6.2f}  diff {d[i]:6.2f}  {"(shot change)" if near < 0.4 else "<-- check"}')
