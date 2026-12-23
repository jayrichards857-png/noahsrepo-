# ================= MUSIC =================
music = np.zeros((2, N))
def put(x, at, gain=1.0, pan=0.0, bus=None):
    bus = music if bus is None else bus
    i = int(round(at * SR)); st = pan_st(x, pan) if x.ndim == 1 else x
    if i < 0: st = st[:, -i:]; i = 0
    L = min(st.shape[1], N - i)
    if L > 0: bus[:, i:i + L] += gain * st[:, :L]
def line(seq, fn, gain=1.0, pan=0.0):   # [(note, start, length), ...]
    for nm, at, d in seq: put(fn(hz(nm), d), at, gain, pan)
def rel(n, dur, a, r): t = tt(n); return np.minimum(1, t / a) * np.clip((dur + r - t) / r, 0, 1)
def tremolo(notes, dur, vel=0.2, rate=11, bright=1700, att=0.3, rl=0.3): x = strings(notes, dur, vel, att, rl, bright); return x * (0.62 + 0.38 * np.sin(2 * np.pi * rate * tt(len(x))))
def clarinet(f, dur, vel=0.2):   # odd harmonics, a soft reed, vibrato only on held notes
    n = int((dur + 0.07) * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(f * (1 - 0.008 * np.exp(-t / 0.025)) * (1 + 0.0026 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.25) / 0.25, 0, 1))) / SR
    x = np.sin(ph) + 0.06 * np.sin(2 * ph) + 0.42 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph) + 0.2 * np.sin(5 * ph) + 0.09 * np.sin(7 * ph) + 0.04 * np.sin(9 * ph) + 0.02 * filt(nz(n), 1500, 6000)
    return vel * norm(filt(x, 80, 4200, 2)) * rel(n, dur, 0.03, 0.07)
def bassoon(f, dur, vel=0.25):
    n = int((dur + 0.06) * SR); t = tt(n); ph = 2 * np.pi * f * np.cumsum(1 + 0.004 * np.sin(2 * np.pi * 5 * t)) / SR
    x = 0.7 * np.sin(ph) + np.sin(2 * ph) + 0.9 * np.sin(3 * ph) + 0.55 * np.sin(4 * ph) + 0.35 * np.sin(5 * ph) + 0.2 * np.sin(6 * ph) + 0.12 * np.sin(8 * ph)
    return vel * norm(filt(x, 60, 1900, 2)) * rel(n, dur, 0.018, 0.06)
def accordion(notes, dur, vel=0.2, att=0.04, rl=0.09):   # a musette: three reeds a few cents apart, a breath of bellows
    notes = notes if isinstance(notes, list) else [notes]; n = int((dur + rl) * SR); t = tt(n); x = np.zeros(n)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm
        for c in (-9, 0, 11): ph = np.cumsum(f * 2 ** (c / 1200) * np.ones(n)) / SR + rng.uniform(0, 1); s = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + (2 * (ph % 1) - 1) * 0.6; x += s
    return vel * norm(filt(x, 160, 3400, 2)) * rel(n, dur, att, rl) * (0.93 + 0.07 * np.sin(2 * np.pi * 1.3 * t))
def cello(f, dur, vel=0.25):
    n = int((dur + 0.12) * SR); t = tt(n); ph = np.cumsum(f * (1 + 0.0048 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - 0.18) / 0.25, 0, 1))) / SR; s = (2 * (ph % 1) - 1) + 0.5 * (2 * ((ph * 1.0012 + 0.4) % 1) - 1) + 0.05 * filt(nz(n), 1200, 5000)
    x = 0.6 * filt(s, 60, 800, 2) + 0.4 * filt(s, 220, 420, 2) + 0.25 * filt(s, 900, 2400, 2); return vel * norm(x) * rel(n, dur, 0.06, 0.12)
def violins(f, dur, vel=0.25): return strings([f, f * 1.0009], dur + 0.12, vel, 0.07, 0.16, 3600, 0.005)
def mandolin(f, dur, vel=0.2, rate=13.5):   # paired strings struck back and forth
    x = np.zeros(int((dur + 0.5) * SR))
    for j, at in enumerate(np.arange(0, dur - 0.02, 1 / rate)):
        s = pluck(f, 0.42, 0.75, 0.989) + 0.8 * pluck(f * 1.0035, 0.42, 0.75, 0.989); s = s * (1.0 if j % 2 == 0 else 0.72) * (0.8 + 0.2 * min(1, at / 0.2)); i = int((at + rng.uniform(-0.002, 0.002)) * SR); i = max(0, i); x[i:i + len(s)] += s[:max(0, len(x) - i)]
    return vel * norm(filt(x, 180, 7500, 2)) * seg(len(x), 0.002, 0.3)
def bdrum(vel=1.0):
    n = int(0.6 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(52 * (1 + 1.2 * np.exp(-t * 30))) / SR) * np.exp(-t * 7) + 0.2 * filt(nz(n), 50, 400) * np.exp(-t * 30))
def snare(vel=1.0, dur=0.13):
    n = int(dur * SR); t = tt(n); return vel * norm(filt(nz(n), 900, 7000) * np.exp(-t * 34) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40)) * np.minimum(1, t / 0.001)
def triangle(vel=1.0, dur=1.4):
    n = int(dur * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) for f, a in [(3310, 1), (5230, 0.7), (7420, 0.5)])) * np.exp(-t * 4.5) * np.minimum(1, t / 0.0008)
def waltz(t0, q, chords, t1=99, vel=1.0, acc=True, drum=False):   # oom-pah-pah: a plucked bass note, then two light chords; bass alternates root and fifth
    for b, ch in enumerate(chords):
        T0 = t0 + 3 * q * b
        if T0 >= t1 - 0.03: break
        put(pizz(hz(ch[0]), 0.40 * vel, 0.8), T0, 1.0, -0.08)
        if drum: put(bdrum(0.16 * vel), T0)
        for k in (1, 2):
            at = T0 + k * q
            if at >= t1 - 0.03: break
            for j, nm in enumerate(ch[1:]): put(pizz(hz(nm), (0.15 if k == 1 else 0.12) * vel, 0.4), at + 0.004 * j, 1.0, 0.25 - 0.12 * j)
            if acc: put(accordion(ch[1:], q * 0.42, 0.085 * vel, 0.02, 0.07), at, 1.0, 0.35)
            if drum: put(brushes(0.05 * vel), at, 1.0, 0.2)
def tune(seq, t0, q, fn, gain=1.0, pan=0.0, t1=99, leg=0.94):   # [(note, beats), ...]
    at = t0
    for nm, k in seq:
        if at >= t1 - 0.04: break
        if nm: put(fn(hz(nm), min(k * q, t1 - at) * leg), at, gain, pan)
        at += k * q
# the "smile" theme: it leans up a half step, looks away, and never quite lands in the minor
SM = [('G4', 1.5), ('Ab4', 0.5), ('G4', 1), ('Eb5', 2), ('D5', 1), ('C5', 1), ('B4', 1), ('D5', 1), ('G4', 3)]
SM2 = [('G4', 1.5), ('Ab4', 0.5), ('G4', 1), ('F5', 2), ('Eb5', 1), ('D5', 1), ('C5', 1), ('B4', 1), ('C5', 3)]
SJ = [('G4', 1.5), ('A4', 0.5), ('G4', 1), ('E5', 2), ('D5', 1), ('C5', 1), ('B4', 1), ('D5', 1), ('G5', 3)]          # and in the major, where it does
SJ2 = [('A5', 1.5), ('G5', 0.5), ('E5', 1), ('F5', 2), ('E5', 1), ('D5', 1), ('E5', 1), ('B4', 1), ('C5', 3)]
UP = lambda s, k: [(n and n[:-1] + str(int(n[-1]) + k), d) for n, d in s]
