# ---------------- instruments ----------------
def brass(notes, dur, vel=1.0, att=0.06, rel=0.3, bright=2600, vib=0.003):  # brass section: saws that open up on the attack
    n = int(dur * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for det in (-0.003, 0.0, 0.0035):
            v = 1 + vib * np.sin(2 * np.pi * (5.0 + det * 300) * t + rng.uniform(0, 6)) * np.clip((t - 0.2) / 0.3, 0, 1)
            ph = np.cumsum(f * (1 + det) * v) / SR; x += 2 * (ph % 1) - 1
    dark = filt(x, 50, bright * 0.3, 2); brt = filt(x, 50, bright, 2)
    b = np.minimum(1, t / att) * (0.5 + 0.5 * np.exp(-t / 0.3))
    e = np.minimum(1, t / att) * np.minimum(1, np.maximum(0, (dur - t) / rel))
    return vel * norm(dark + (brt - dark) * b) * e
def horn(f, dur, vel=1.0): return brass([f], dur, vel, 0.12, min(0.5, dur * 0.4), 1500, 0.004)
def celesta(f, dur=2.2, vel=1.0):
    n = int(dur * SR); t = tt(n)
    x = sum(a * np.sin(2 * np.pi * f * m * t + rng.uniform(0, 6)) * np.exp(-t * d) for m, a, d in [(1, 1, 2.2), (2.0, 0.35, 4.5), (3.0, 0.08, 7), (4.0, 0.12, 9)])
    x += 0.15 * filt(nz(n), 2000, 9000) * np.exp(-t * 200)
    return vel * norm(x) * np.minimum(1, t / 0.0015)
def harp(f, dur=1.6, vel=1.0):
    x = pluck(f, dur, 0.35, 0.997); n = len(x); t = tt(n); x = x + 0.4 * np.sin(2 * np.pi * f * t) * np.exp(-t * 2.5)
    return vel * norm(filt(x, 60, 5000, 2)) * seg(n, 0.001, 0.2)
def pizz(f, vel=1.0, dur=0.55):
    x = pluck(f, dur, 0.28, 0.986); n = len(x); t = tt(n); x = x + 0.25 * np.sin(2 * np.pi * f * t) * np.exp(-t * 9)
    return vel * norm(filt(x, 60, 3500, 2)) * seg(n, 0.001, 0.12)
def glock(f, dur=1.2, vel=1.0):
    n = int(dur * SR); t = tt(n); x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in [(1, 1, 3), (2.76, 0.4, 7), (5.4, 0.2, 12)])
    return vel * norm(x) * np.minimum(1, t / 0.001)
def cymbal(vel=1.0, dur=2.6):
    n = int(dur * SR); t = tt(n); x = filt(nz(n), 2500, 14000) * np.exp(-t * 1.6)
    x += 0.25 * sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t * 2.5) for f in (3120, 4470, 5530, 7210))
    return vel * norm(x) * np.minimum(1, t / 0.002)
def swell_cym(dur=1.6, vel=1.0):  # a soft mallet roll on a suspended cymbal, rising
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 3000, 12000)) * (t / dur) ** 2.2 * seg(n, 0.01, 0.05)
def troll(f, dur, v0=0.2, v1=1.0, rate=18):  # timpani roll
    x = np.zeros(int((dur + 1.0) * SR))
    for k, at in enumerate(np.arange(0, dur, 1 / rate)):
        s = timp(f, 1.0, 0.6) * (v0 + (v1 - v0) * at / dur) * (0.8 + 0.2 * (k % 2)); i = int(at * SR); x[i:i + len(s)] += s
    return x
def woodblock(vel=1.0, f=900):
    n = int(0.12 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 45) + 0.3 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 70))
def brushes(vel=1.0, dur=0.18):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 2500, 9000)) * np.exp(-t * 18) * np.minimum(1, t / 0.004)

