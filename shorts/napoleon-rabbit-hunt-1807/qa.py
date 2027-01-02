# Frame-to-frame difference scan: flags sudden jumps (pops, teleports, flicker) that are not at shot changes.
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob('frames/*.jpg')); print(len(files), 'frames')
CUTS = [1.58, 3.34, 5.14, 7.72, 10.05, 12.95, 14.8, 17.5, 19.3, 21.62, 23.46, 24.82, 26.1, 27.85, 29.72, 31.88, 34.2, 37.14, 38.36, 40.34, 42.34, 44.4, 46.7, 48.84, 50.02, 52.45, 54.66, 56.5, 57.66, 58.3, 60.02, 63.62]   # shot changes
prev = None; d = []
for f in files:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    d.append(np.abs(a - prev).mean() if prev is not None else 0); prev = a
d = np.array(d); med = np.median(d[1:])
print(f'median diff {med:.2f}, p99 {np.percentile(d, 99):.2f}')
for i in [i for i in np.argsort(d)[::-1] ][:32]:
    t = i / 30; near = min(abs(t - c) for c in CUTS)
    print(f'frame {i+1:5d}  t={t:6.2f}  diff {d[i]:6.2f}  {"(shot change)" if near < 0.4 else "<-- check"}')
