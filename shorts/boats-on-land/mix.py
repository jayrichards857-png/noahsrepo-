# Build the dialogue + SFX + ambience track and per-speaker mouth data.
import numpy as np, subprocess, json
SR = 44100
def load(path, tempo=1.0):
    af = f"atempo={tempo}" if tempo != 1.0 else "anull"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
# (line, speaker, start)  speakers: M main, F friend, P pedestrian
PLAN = [("01","M",0.25),("02","M",3.82),("03","F",9.15),("04","M",11.62),("05","F",16.40),("06","M",18.00),
        ("07","M",21.75),("08","P",29.10),("09","M",30.30),("10","M",32.55),("11","M",38.15),("12","F",43.10),
        ("13","M",45.10),("14","M",47.35),("15","M",50.35)]
TEMPO = {"M": 1.2, "F": 1.08, "P": 1.08}
END = 55.2
N = int(END * SR)
tracks = {k: np.zeros(N, np.float32) for k in "MFP"}
lines = []
for name, spk, st in PLAN:
    a = load(f"trim/{name}.wav", TEMPO[spk]); a *= 0.9 / max(1e-6, np.abs(a).max())
    i = int(st * SR); tracks[spk][i:i + len(a)] += a[:N - i]
    lines.append({"line": name, "speaker": spk, "start": st, "end": round(st + len(a) / SR, 3)})
t = np.arange(N) / SR
sfx = np.zeros(N, np.float32)
rng = np.random.default_rng(3)
def put(sig, at, gain=1.0):
    i = int(at * SR); sfx[i:i + len(sig)] += gain * sig[:N - i]
def whoosh(dur=0.35):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    # band-limited noise that sweeps up then fades
    out = np.zeros(n, np.float32); y1 = 0.0; y2 = 0.0
    for k in range(n):
        f = 0.02 + 0.25 * (k / n)
        y1 += f * (x[k] - y1); y2 += f * (y1 - y2); out[k] = y1 - y2
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    return out * env / (np.abs(out).max() + 1e-6)
def horn(dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 98 * tt)) + 0.8 * np.sign(np.sin(2 * np.pi * 123.5 * tt)) + 0.4 * np.sin(2 * np.pi * 196 * tt)
    env = np.minimum(1, tt / 0.03) * np.minimum(1, (dur - tt) / 0.08)
    # soften with a one-pole low-pass
    out = np.zeros(n, np.float32); y = 0.0
    for k in range(n): y += 0.18 * (s[k] - y); out[k] = y
    return 0.5 * out * env / (np.abs(out).max() + 1e-6)
def boom(dur=1.6):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 38 + 90 * np.exp(-tt * 9); ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.tanh(2.2 * np.sin(ph)) * np.exp(-tt * 2.6)).astype(np.float32)
def rumble(dur):
    n = int(dur * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32); y = 0.0
    for k in range(n): y += 0.012 * (x[k] - y); out[k] = y
    out = out / (np.abs(out).max() + 1e-6) + 0.35 * np.sin(2 * np.pi * 42 * tt) * (1 + 0.3 * np.sin(2 * np.pi * 7 * tt))
    return out * np.minimum(1, tt / 0.6) * np.minimum(1, (dur - tt) / 0.5)
for at in [3.70, 20.35, 30.25, 41.1]: put(whoosh(), at, 0.22)          # comedic zooms
put(rumble(5.4), 48.6, 0.22)                                              # yacht rolling in and away
put(horn(0.32), 51.95, 0.55); put(horn(0.85), 52.35, 0.55)                # honk-hoooonk
put(boom(), 54.0, 0.6)                                                    # freeze-frame hit
# ambience: soft distant traffic + a few bird chirps, very low
amb = rng.standard_normal(N).astype(np.float32); y = 0.0; lp = np.zeros(N, np.float32)
for k in range(0, N): y += 0.004 * (amb[k] - y); lp[k] = y
lp = lp / np.abs(lp).max() * 0.05
for c in [1.2, 6.7, 13.9, 19.4, 26.8, 33.1, 41.5, 46.2]:
    for j in range(3):
        n = int(0.07 * SR); tt = np.arange(n) / SR; f = 3600 + 1400 * np.sin(np.pi * tt / 0.07)
        ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.07) * 0.018
        i = int((c + j * 0.11) * SR); lp[i:i + n] += ch
voice = tracks["M"] + tracks["F"] + tracks["P"]
fade = np.ones(N, np.float32); fade[int(54.0 * SR):] = np.linspace(1, 0.25, N - int(54.0 * SR))  # ambience dips on the freeze
mix = 0.92 * voice + sfx + lp * fade
mix *= 0.95 / np.abs(mix).max()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", "mix.wav"], input=mix.astype(np.float32).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ar", "16000", "-c:a", "pcm_s16le", "dialogue16k.wav"], input=voice.astype(np.float32).tobytes())
# mouth data: loudness per video frame for each speaker, 0..1
FPS = 30; hop = SR // FPS; amp = {}
for k, tr in tracks.items():
    fr = len(tr) // hop; r = np.sqrt((tr[:fr * hop].reshape(fr, hop) ** 2).mean(1)); r = np.clip(r / (np.percentile(r[r > 0.01], 95) + 1e-6), 0, 1)
    amp[k] = [round(float(v), 3) for v in r]
json.dump({"amp": amp, "lines": lines, "duration": END}, open("audio.json", "w"))
print(json.dumps(lines))
