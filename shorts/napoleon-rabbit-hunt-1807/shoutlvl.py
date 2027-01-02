# how loud each shout is against the narrator and against everything else, in the same moment
import re, subprocess, numpy as np
s = open('_stem.py').read(); a = "for a, k, p, q, rt, far, v, pan in SHOUT:"; assert s.count(a) == 1
open('_stem0.py', 'w').write(s.replace(a, "for a, k, p, q, rt, far, v, pan in []:").replace("'stems.npy'", "'stems0.npy'").replace("mix_raw.wav", "mix_raw0.wav")); subprocess.run(['python3', '_stem0.py'], capture_output=True)
A, B = np.load('stems.npy'), np.load('stems0.npy'); SR = 44100; y = A[2] - B[2]; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-7)
ns = {}; exec(re.search(r'SHOUT = \[.*?\n?\]\n', s, re.S)[0], ns)
spk = [db(A[0][i:i + 4410]) for i in range(0, A.shape[1] - 4410, 4410)]; ref = np.percentile([v for v in spk if v > -40], 60); print(f'narrator while speaking {ref:.1f} dB')
for a, k, p, q, *r in ns['SHOUT']:
    i = max(0, int(a * SR)); w = range(i, min(len(y) - 4410, i + int((q - p) / .85 * SR)), 2205); v = max((db(y[j:j + 4410]), j) for j in w); j = v[1]; print(f'{a:6.2f} {k:7s} loudest {v[0]:6.1f} ({v[0] - ref:+.0f} to narrator) | that moment: voice {db(A[0][j:j + 4410]):6.1f} music {db(A[1][j:j + 4410]):6.1f} other fx {db(B[2][j:j + 4410]):6.1f}')
