# Flicker scan that ignores the on-screen counters and captions and subtracts what camera motion alone explains: for each shot, frames whose
# one-frame reversals stand out from their neighbours.   python3 flick2.py
import numpy as np
from flick import load, SKIP
from multiprocessing import Pool
def one(i):
    a, b, c = load(i - 1), load(i), load(i + 1); d1, d2 = b - a, c - b; s = np.where(d1 * d2 < 0, np.minimum(abs(d1), abs(d2)), 0); s[:62] = 0; s[165:210] = 0
    return float(s.mean()), float(np.abs(b - a)[62:165].mean()), float(b.mean())
if __name__ == '__main__':
    with Pool(2) as p: L = np.array(p.map(one, range(2, 1656), 60))
    r = L[:, 0] / (L[:, 1] + 1); m = np.array([np.median(r[max(0, i - 6):i + 7]) for i in range(len(r))]); k = r / (m + .02); t = np.arange(2, 1656) / 30 - 1 / 30
    ok = np.array([min(abs(x - c) for c in SKIP) > 0.12 for x in t]); print('frames that flicker more than their neighbours:'); [print(f'  t={t[i]:.2f} x{k[i]:.2f} reversal {L[i,0]:.2f}') for i in np.argsort(-k * ok)[:12]]
    br = np.abs(np.diff(L[:, 2], 2)); ok2 = ok[1:-1]; print('sudden brightness blips:'); [print(f'  t={t[i+1]:.2f} {br[i]:.2f}') for i in np.argsort(-br * ok2)[:8]]
