# voice: the four lines placed on the picture's beats
v = load('narration.wav'); voice = np.zeros(N)
for a, b, off in [(0.0, 3.55, 0.0), (3.55, 6.95, 0.60), (7.30, 9.88, 1.45), (9.88, 12.3, 2.14)]:
    x = v[int(a * SR):int(b * SR)].copy(); f = int(0.01 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    i = int((a + off) * SR); L = min(len(x), N - i); voice[i:i + L] += x[:L]
music = np.zeros((2, N)); fx = Bus()
def put(x, at, g=1.0, pan=0.0):
    i = int(at * SR); st = pan_st(x, pan) if x.ndim == 1 else x; L = min(st.shape[1], N - i)
    if L > 0: music[:, i:i + L] += g * st[:, :L]
B = 60 / 100
def kick(vel=1.0):
    n = int(0.3 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t * 35)) / SR) * np.exp(-t * 12))
def hat(vel=1.0):
    n = int(0.05 * SR); t = tt(n); return vel * norm(filt(nz(n), 7000, 14000) * np.exp(-t * 90))
CH = [['C4', 'E4', 'G4'], ['A3', 'C4', 'E4'], ['F3', 'A3', 'C4'], ['G3', 'B3', 'D4']]
MEL = ['E5', 'G5', 'C6', 'G5', 'A5', 'G5', 'E5', 'D5']
def groove(t0, t1, vel=1.0, drums=True):
    k = 0; t = t0
    while t < t1 - 1e-6:
        c = CH[(k // 8) % 4]
        if k % 2 == 0: put(piano(hz(MEL[k % 8]), 0.9, 0.22 * vel), t, 1.0, 0.15)
        if k % 4 == 0: put(piano(hz(c[0]) / 2, 1.4, 0.3 * vel), t, 1.0, -0.1); put(pad(c, 4 * B / 2 + 0.3, 0.05 * vel, 0.05, 0.3), t, 1.0)
        if drums:
            if k % 4 == 0: put(kick(0.35 * vel), t)
            put(hat(0.08 * vel * (1.3 if k % 2 else 0.8)), t, 1.0, 0.3)
        t += B / 2; k += 1
groove(0.0, 8.85)                       # the cute, dry loop for the town and the office
groove(10.41, 11.85, 1.3)               # the celebration: the loop comes back, louder
groove(11.85, 15.0, 1.1)                # end card
put(boom(1.6, 0.4, 60, 34), 11.85)
fx.add(whoosh(0.35, 0.8), 3.85, 0.02); fx.add(whoosh(0.35, 0.8), 11.7, 0.02)
for k in range(int((8.6 - 4.1) * 11)):                                      # keyboard clicks while he types
    at = 4.1 + k / 11 + 0.02 * np.sin(k * 7.1); fx.add(click(1.0, 0.01, 1800, 7000), at, 0.012 * (0.7 + 0.3 * np.sin(k * 3.3)), pan=0.1)
n = int(0.6 * SR); t = tt(n); horn = norm(np.sign(np.sin(2 * np.pi * (520 + 60 * np.sin(2 * np.pi * 7 * t)) * t)) * seg(n, 0.02, 0.15)); horn = filt(horn, 300, 4000)
fx.add(boom(0.5, 0.6, 140, 60), 10.4, 0.05); fx.add(norm(horn), 10.45, 0.03, pan=0.2)
for k in range(40): fx.add(click(1.0, 0.004, 3000, 10000), 10.45 + k * 0.03, 0.006 * np.exp(-k * 0.06), pan=np.sin(k) * 0.5)   # confetti crackle
# mix: music well under the voice, ducked while he talks
hop = 441; fr = N // hop; rms = np.sqrt((voice[:fr * hop].reshape(fr, hop) ** 2).mean(1)); act = np.clip((20 * np.log10(rms + 1e-6) + 42) / 14, 0, 1)
env = np.zeros(fr); y = 0
for i, a in enumerate(act): y += (0.5 if a > y else 0.04) * (a - y); env[i] = y
duck = np.interp(np.arange(N), np.arange(fr) * hop, env)
lv = lambda x: 20 * np.log10(np.sqrt(((x if x.ndim == 1 else x.mean(0)) ** 2).mean()) + 1e-9)
music = reverb(music, 1.6, 0.18, seed=4); mg = 10 ** ((lv(voice) - 12 - lv(music)) / 20)
mix = np.stack([voice, voice]) + music * mg * (1 - 0.4 * duck) + fx.y * 2.0 * (1 - 0.3 * duck)
fo = int(0.4 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo)
mix *= 0.89 / np.abs(mix).max()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", "mix_raw.wav"], input=np.clip(mix.T, -1, 1).astype(np.float32).tobytes(), check=True)
print('ok', round(lv(voice), 1), round(lv(music * mg), 1))
