# the first version's voices against the narrator and against the real shouts
import re, subprocess, numpy as np
s = open('_stem.py').read(); open('_stemb.py', 'w').write(re.sub(r"BUNNY = [.\d]+", "BUNNY = 0.0", s, count=1).replace("'stems.npy'", "'stemsb.npy'").replace("mix_raw.wav", "mix_rawb.wav")); subprocess.run(['python3', '_stemb.py'], capture_output=True)
A, B = np.load('stems.npy'), np.load('stemsb.npy'); y = A[2] - B[2]; SR = 44100; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-7)
for a, b in ((0, 1.5), (5.1, 7.7), (37.1, 38.3), (40.3, 42.3), (44.8, 46.7), (46.7, 48.8), (60, 63.6)): i, j = int(a * SR), int(b * SR); w = range(i, j - 4410, 4410); print(f'{a:5.1f}-{b:4.1f} bunnies loudest {max(db(y[k:k+4410]) for k in w):6.1f} mean {db(y[i:j]):6.1f} | everything but the voice loudest {max(db(A[2][k:k+4410] + A[1][k:k+4410]) for k in w):6.1f} (narrator speaks at -23.4)')
