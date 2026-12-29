# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE FLYING HOT DOG: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in C. A ballpark organ owns the tune. When the lawyers arrive the same tune goes on tiptoe (plucked strings, a pompous
# bassoon), the high court hears it as a hymn, the jury gets a drum roll, and the organ brings it home for the last question.
# (It does not quote any real ballpark song, rally call or team music.)
'''
SFX = r'''
B = 0.5
low = lambda x, f=420: norm(filt(x, 30, f))
def batcrack(vel=1.0, seed=3):   # ash on leather: a hard knock, a short ring
    r = np.random.default_rng(seed); n = int(0.30 * SR); t = tt(n); return vel * norm(.9 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 55) + .7 * np.sin(2 * np.pi * 1180 * t) * np.exp(-t * 80) + filt(r.standard_normal(n), 700, 8000) * np.exp(-t * 190) + .25 * np.sin(2 * np.pi * 150 * t) * np.exp(-t * 28))
def foil(d=0.3, vel=1.0, seed=4, rate=130):   # kitchen foil crinkling: many tiny bright clicks
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 400)
    for _ in range(int(rate * d)): i = r.integers(0, max(1, n)); m = 300; x[i:i + m] += r.uniform(.15, 1) ** 2 * filt(r.standard_normal(m), 3200, 12000) * np.exp(-tt(m) * r.uniform(500, 1500))
    return vel * norm(x[:n]) * seg(n, .004, min(.08, d * .4))
def spinfoil(d, vel=1.0, f0=7.0, f1=12.0, seed=5):   # a wrapped hot dog turning end over end through the air: a fluttering whoosh
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = 2 * np.pi * np.cumsum(np.linspace(f0, f1, n)) / SR; g = (.5 + .5 * np.sin(ph)) ** 1.8
    return vel * norm(filt(r.standard_normal(n), 350, 2600) * g + .28 * filt(r.standard_normal(n), 3500, 10000) * g ** 2)
def bonkx(vel=1.0, f=330):   # soft, wrapped, and unmistakable
    n = int(0.40 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .55 * np.exp(-t * 42))) / SR) * np.exp(-t * 15) + .5 * np.sin(2 * np.pi * np.cumsum(f * 1.52 * (1 + .3 * np.exp(-t * 50))) / SR) * np.exp(-t * 24) + .45 * filt(np.random.default_rng(6).standard_normal(n), 200, 3000) * np.exp(-t * 60))
def kernels(d=0.7, vel=1.0, seed=7, rate=70):   # popcorn landing on concrete and seat backs
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n + 900)
    for _ in range(int(rate * d)): i = int(n * r.beta(2, 2.4)); m = 700; x[i:i + m] += r.uniform(.2, 1) * (filt(r.standard_normal(m), 1200, 6000) * np.exp(-tt(m) * 420) + .3 * np.sin(2 * np.pi * r.uniform(500, 900) * tt(m)) * np.exp(-tt(m) * 260))
    return vel * norm(x[:n])
def airgun(vel=1.0, seed=8):   # the launcher: a valve thump and a burst of air
    r = np.random.default_rng(seed); n = int(0.7 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(74 * (1 + 1.3 * np.exp(-t * 40))) / SR) * np.exp(-t * 16) + .75 * filt(r.standard_normal(n), 350, 5200) * np.exp(-t * 11) * np.minimum(1, t / .003))
def rainbed(d, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), 1400, 9500) + .5 * filt(r.standard_normal(n), 350, 1400))
def fountain(d, vel=1.0, seed=10): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 500, 5200) * (.8 + .2 * np.sin(2 * np.pi * .35 * t)))
def traffic(d, vel=1.0, seed=11): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 45, 380) * (.6 + .4 * np.sin(2 * np.pi * .31 * t + seed)) + .25 * filt(r.standard_normal(n), 380, 1600) * (.5 + .5 * np.sin(2 * np.pi * .43 * t)))
def passby(d=1.8, vel=1.0, seed=12): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); e = np.exp(-((t - d / 2) / (d * .2)) ** 2); return vel * norm((filt(r.standard_normal(n), 60, 900) + .4 * filt(r.standard_normal(n), 900, 4000) * e) * e)
def tick(vel=1.0, hi=True): n = int(.05 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * (2100 if hi else 1600) * t) * np.exp(-t * 160) + .6 * filt(np.random.default_rng(2).standard_normal(n), 2000, 8000) * np.exp(-t * 300))
def ding(vel=1.0, f=2350): n = int(0.9 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 5) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9))
def slitclick(vel=1.0): n = int(.12 * SR); x = np.zeros(n); a = click(1.0, .016, 900, 5200); x[:len(a)] += a; i = int(.05 * SR); x[i:i + len(a)] += .6 * a; return vel * norm(x)
def pigeons(d=.6, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(430 + 60 * np.sin(2 * np.pi * 3.1 * t)) / SR) * np.clip(np.sin(2 * np.pi * 14 * t), 0, 1) * np.sin(np.pi * t / d))
def marker(d, vel=1.0, seed=13): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 1500, 6500) * (.45 + .55 * np.abs(np.sin(2 * np.pi * 4.2 * t))) + .10 * np.sin(2 * np.pi * 1750 * t) * np.abs(np.sin(2 * np.pi * 4.2 * t)))
def popx(vel=1.0, f=520): n = int(.13 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.1 * t / .13)) / SR) * np.exp(-t * 26)) * np.minimum(1, t / .003)
cheer = lambda d, seed, pts: shaped(crowd(d, 1.0, seed), pts)
walla = lambda d, seed: fade(murmur(d, 1.0, seed, 9), .15, .25)
# the ballpark, under every shot that is set there: rain on seats and roofs, thousands of voices, far fountains
for k, (a, b, r, v) in enumerate(((0, 2.55, .0110, .015), (2.55, 4.1, .010, .020), (4.05, 4.98, .010, .014), (6.35, 7.95, .0045, .011), (7.88, 10.65, .0095, .014), (10.55, 12.95, .0085, .017), (12.85, 15.35, .0085, .020), (27.25, 29.62, .0070, .019), (51.80, 57.2, .0085, .012))):
    fx.add(fade(rainbed(b - a, 1.0, 20 + k), .06, .14), a, r * 1.25, .3 * (-1) ** k); fx.add(walla(b - a, 30 + k), a, v * 1.45, -.15); fx.add(walla(b - a, 50 + k), a, v * 1.05, .45)
for a, b, v in ((0, 2.55, .006), (6.35, 7.95, .012), (51.8, 57.2, .007)): fx.add(fade(fountain(b - a), .1, .2), a, v, -.5)
# 1. here it comes
fx.add(cheer(1.5, 3, [(0, .2), (.5, 1), (1.5, .3)]), .45, .030, .2); fx.add(foil(.25, 1.0, 1), .08, .035, .1); fx.add(whoosh(.30, 1.0), .56, .050); fx.add(shaped(spinfoil(1.88, 1.0, 5.5, 11), [(0, .16), (1.1, .42), (1.7, 1), (1.88, .85)]), .66, .150, .05); fx.add(foil(.5, 1.0, 2, 90), 1.95, .040, .1)
# 2. the team trots in
[fx.add(low(boot(1.0, 60 + j), 900), 2.60 + .117 * j, .030 * (.7 + .5 * hsh(j, 2)), -.4 + .8 * hsh(j, 3)) for j in range(12)]; fx.add(claps(1.5, 1.0, 6, 60), 2.58, .020, .3); fx.add(cheer(1.4, 5, [(0, .5), (.6, 1), (1.4, .5)]), 2.62, .020, -.3)
# 3. bonk
fx.add(whoosh(.24, 1.0), 4.03, .050, -.2); fx.add(bonkx(1.0, 330), 4.315, .20); fx.add(foil(.22, 1.0, 9), 4.32, .060, .1); fx.add(kernels(.62, 1.0, 7), 4.36, .045, .1); fx.add(cheer(.7, 7, [(0, 0), (.1, 1), (.7, 0)]), 4.36, .030, .3)
# 4. a hot dog in the rain, slowly
fx.add(shaped(spinfoil(1.5, 1.0, 2.6, 2.6, 6), [(0, .7), (.7, 1), (1.5, .4)]), 4.93, .070); fx.add(shaped(low(wind(1.5, 1.0, 21, 300), 600), [(0, .4), (.7, 1), (1.5, .2)]), 4.93, .034); [fx.add(foil(.10, 1.0, 40 + j, 60), 5.05 + .27 * j, .016, .3 * (-1) ** j) for j in range(5)]; [fx.add(glock(hz(q), .8, .5), 5.02 + .19 * j, .006, .5 * (-1) ** j) for j, q in enumerate(['E6', 'G6', 'D7', 'C7', 'A6', 'G7'])]
# 5. over the lights
fx.add(shaped(whoosh(.9, 1.0), [(0, .3), (.4, 1), (.9, 0)]), 6.33, .034); fx.add(cheer(1.4, 9, [(0, .2), (.7, 1), (1.4, .4)]), 6.45, .018)
# 6. hot dogs here
[fx.add(soft(1.0, 40 + j), 8.0 + .55 * j, .012, -.3) for j in range(4)]; fx.add(foil(.2, 1.0, 11), 8.35, .018, -.3); fx.add(foil(.2, 1.0, 12), 9.6, .018, -.3); fx.add(claps(1.0, 1.0, 9, 30), 9.3, .010, .5)
# 7. the lion
fx.add(low(thud(1.0, 21, 100), 700), 12.02, .080); fx.add(cheer(1.5, 11, [(0, 0), (.35, 1), (1.5, .4)]), 11.55, .034, .2); fx.add(claps(1.4, 1.0, 12, 80), 11.5, .020, -.3); fx.add(foil(.3, 1.0, 13), 11.5, .030, .1); [fx.add(low(boot(1.0, 80 + j), 700), 10.7 + .30 * j, .022) for j in range(4)]
# 8. hot dogs away
for j, a in enumerate((12.95, 13.30, 13.62, 13.95, 14.20, 14.45, 14.75)): fx.add(whoosh(.26, 1.0), a - .06, .038, .4 * (-1) ** j); fx.add(shaped(spinfoil(.8, 1.0, 9, 9, 60 + j), [(0, 1), (.8, .15)]), a, .034, .4 * (-1) ** j)
[(fx.add(airgun(1.0, 8 + j), a, .130, .2), fx.add(foil(.2, 1.0, 14 + j), a + .02, .026, .2)) for j, a in enumerate((13.50, 14.60))]; fx.add(cheer(2.2, 13, [(0, .4), (1.0, 1), (2.2, .6)]), 12.95, .034, -.2); fx.add(claps(2.0, 1.0, 14, 80), 13.1, .016, .4)
# 9. in the face
fx.add(walla(.6, 70), 15.28, .014); fx.add(shaped(low(rainbed(1.5, 1.0, 71), 700), [(0, .2), (.3, 1), (1.2, 1), (1.5, 0)]), 15.72, .020); fx.add(shaped(low(spinfoil(1.0, 1.0, 1.6, 2.4, 72), 900), [(0, .2), (.8, 1), (1.0, .8)]), 15.75, .080); fx.add(boom(1.4, 1.0, 52, 34), 15.78, .030); fx.add(shaped(whoosh(.18, 1.0), [(0, .3), (.12, 1), (.18, .6)]), 16.58, .060)
fx.add(bonkx(1.0, 300), 16.715, .24); fx.add(low(thud(1.0, 22, 90), 500), 16.715, .16); fx.add(foil(.3, 1.0, 16), 16.72, .065, .15); fx.add(kernels(.75, 1.0, 17, 80), 16.80, .050, .1); fx.add(cheer(.72, 15, [(0, 0), (.12, 1), (.72, 0)]), 16.76, .028, .3); fx.add(fade(rainbed(.5, 1.0, 73), .1, .2), 16.95, .008)
# 10. the slit lamp; the model eye
fx.add(slitclick(1.0), 17.62, .040, .1); fx.add(slitclick(1.0), 18.55, .030, .1); fx.add(marker(.5, .8, 15), 18.05, .006, .5); fx.add(ding(1.0, 1900), 17.50, .003, .4); fx.add(silk(.3, 1.0, 62), 18.9, .010, .3)
fx.add(tap(1.0), 19.33, .024, -.1); fx.add(shaped(silk(1.0, 1.0, 63), [(0, .1), (.5, 1), (1.0, .1)]), 19.45, .030); fx.add(shaped(low(rustle(1.0, 1.0, 40, 200, 1500, 8), 1300), [(0, .1), (.6, 1), (1.0, .2)]), 19.45, .030)
# 11. the courthouse
fx.add(fade(traffic(1.95, 1.0, 11), .08, .15), 21.05, .040, -.3); fx.add(passby(1.7, 1.0, 12), 21.15, .024, -.5); fx.add(shaped(flap(1.6, 1.0, 5), [(0, .3), (.8, 1), (1.6, .3)]), 21.15, .010, .4); [fx.add(crunch(.8), 21.25 + .28 * j, .012, .4) for j in range(6)]; fx.add(paper(1.0, .30), 21.62, .036, .1); fx.add(low(stampx(1.0), 1500), 22.06, .030, .1); fx.add(passby(1.5, 1.0, 14), 22.0, .016, .5)
# 12. frozen: a clock, and one long breath of air
fx.add(shaped(low(whoosh(.7, 1.0), 900), [(0, 1), (.7, 0)]), 22.90, .060); [fx.add(tick(1.0, j % 2 == 0), 23.05 + .25 * j, .020, .25 * (-1) ** j) for j in range(8)]; fx.add(shaped(low(wind(2.1, 1.0, 26, 240), 500), [(0, .5), (1.0, 1), (2.1, .3)]), 22.98, .024); [fx.add(tap(.6), 23.12 + .052 * j, .008, -.4 + .05 * j) for j in range(17)]
# 13. the team's side
[fx.add(low(tap(1.0), 1600), a, .032, -.3) for a in (25.62, 26.02, 26.42)]; [fx.add(soft(1.0, 90 + j), 25.2 + .5 * j, .014, .1) for j in range(3)]; fx.add(creak(.3, 1.0, 240, 21), 26.9, .006, .5)
# 14. unexpected things
fx.add(batcrack(1.0, 3), 27.30, .150, -.5); fx.add(shaped(whoosh(.36, 1.0), [(0, .3), (.27, 1), (.36, .2)]), 27.33, .080, .2); fx.add(low(thud(1.0, 24, 260), 1500), 27.78, .040, .5); fx.add(cheer(1.8, 17, [(0, 0), (.3, 1), (1.8, .4)]), 27.5, .030, .2); [fx.add(low(popx(1.0, 170), 900), a, .070, q) for a, q in ((28.62, -.4),)]; fx.add(kernels(1.2, 1.0, 19, 70), 28.10, .050, .1)
# 15. Jefferson City in June
fx.add(shaped(flap(1.9, 1.0, 5), [(0, .3), (1.0, 1), (1.9, .4)]), 29.62, .010, .4); [fx.add(lark(1.0, .8, s), a, .010, q) for s, a, q in ((3, 29.7, .5), (5, 30.7, -.5))]; fx.add(pigeons(.6), 30.1, .006, .2); [fx.add(soft(1.0, 100 + j), 29.7 + .30 * j, .020, -.1 + .1 * (-1) ** j) for j in range(6)]; fx.add(fade(traffic(2.0, 1.0, 16), .1, .2), 29.58, .014, -.4)
# 16. the gavel
fx.add(paper(1.0, .3), 32.0, .014, -.4); fx.add(creak(.3, 1.0, 200, 24), 32.6, .008, .4); fx.add(gavel(1.0), 33.70, .200); fx.add(low(thud(1.0, 26, 110), 500), 33.70, .080)
# 17. ordinary, ordinary, not ordinary
[(fx.add(stampx(1.0), a, .060, q), fx.add(tap(1.0), a, .030, q)) for a, q in ((34.77, -.4), (35.12, 0.0))]; fx.add(stampx(1.0), 35.93, .110, .3); fx.add(foil(.25, 1.0, 18), 35.40, .020, .3)
fx.add(paper(1.0, .3), 36.85, .010, -.6); fx.add(paper(1.0, .28), 37.95, .009, .6); fx.add(soft(1.0, 105), 36.5, .008, .6); fx.add(soft(1.0, 106), 37.0, .008, .6)
# 18. the card
fx.add(walla(4.0, 75), 38.9, .0050, -.3); fx.add(walla(2.05, 76), 42.9, .0045, .3); fx.add(walla(2.1, 77), 25.15, .0040, .3)
[fx.add(soft(1.0, 110 + j), 38.98 + .45 * j, .024, -.1) for j in range(3)]; fx.add(paper(1.0, .25), 39.20, .022, .1); fx.add(shaped(whoosh(.34, 1.0), [(0, .3), (.2, 1), (.34, .3)]), 42.00, .050, .1); fx.add(paper(1.0, .24), 42.10, .040, .1); fx.add(stampx(1.0), 42.34, .060, .1); fx.add(creak(.3, 1.0, 220, 25), 40.9, .006, -.5)
# 19. the jury; the form
fx.add(creak(.35, 1.0, 190, 26), 43.3, .012, .4); fx.add(silk(.4, 1.0, 66), 43.9, .010, -.3); fx.add(silk(.3, 1.0, 67), 45.0, .014, .1)
[(fx.add(marker(.36, 1.0, 13 + j), a, .034, .15), fx.add(marker(.36, 1.0, 23 + j), a + .42, .034, .15), fx.add(tap(.7), a, .014, .15), fx.add(tap(.7), a + .42, .012, .15)) for j, a in enumerate((45.30, 46.42))]; fx.add(tap(1.0), 47.50, .024, .3)
# 20. six years of models popping up
YT = YEARS
[(fx.add(popx(1.0, 420 + 60 * j), a - .20, .040, .1), fx.add(low(thud(1.0, 60 + j, 200), 1200), a + .04, .036, .1)) for j, a in enumerate(YT)]; [fx.add(soft(1.0, 120 + j), 47.75 + .46 * j, .014, 0.0) for j in range(9)]
# 21. one more
fx.add(whoosh(.28, 1.0), 52.92, .040, -.3); fx.add(shaped(spinfoil(.95, 1.0, 9, 9, 90), [(0, .4), (.7, 1), (.95, .8)]), 53.0, .070, -.1); fx.add(low(thud(1.0, 28, 240), 1600), 53.94, .100, -.1); fx.add(foil(.32, 1.0, 21), 53.95, .070, -.1); fx.add(cheer(1.9, 19, [(0, 0), (.3, 1), (1.9, .1)]), 54.05, .026, .2); fx.add(claps(1.9, 1.0, 22, 60), 54.1, .014, -.4)
fx.add(foil(.3, 1.0, 23), 55.35, .014, -.1)
'''
import json, os
yt = json.load(open('years.json')) if os.path.exists('years.json') else [47.95, 48.4, 49.2, 50.0, 50.7, 51.3]
SFX = SFX.replace('YEARS', repr(yt))
LIB = open('muslib.txt').read()
MUS = LIB + r'''
def horg(notes, d, v=0.2, bright=1.0, rel=0.09, seed=1, rate=6.4):   # a ballpark electric organ: nine drawbars, a key click, a rotating speaker
    n = int((d + rel) * SR); t = tt(n); x = np.zeros(n); am = 1 + .16 * np.sin(2 * np.pi * rate * t + seed); fm = .0016 * np.sin(2 * np.pi * rate * t + seed + 1.2)
    for nm in notes:
        f = hz(nm) if isinstance(nm, str) else nm; ph = 2 * np.pi * np.cumsum(f * (1 + fm)) / SR
        for m, a in ((.5, .55), (1.5, .30), (1, 1.0), (2, .62), (3, .34 * bright), (4, .30 * bright), (5, .10 * bright), (6, .12 * bright), (8, .13 * bright)): x += a * np.sin(ph * m)
        x += .5 * filt(np.random.default_rng(int(f)).standard_normal(n), 1500, 6500) * np.exp(-t * 170)
    x = x / max(1, len(notes)) ** .7; return v * .30 * x * am * np.minimum(1, t / .006) * np.clip((d + rel - t) / rel, 0, 1)
def og(ch, at, d, v=0.2, b=1.0, pan=0.0): put(horg(ch, d, v, b), at, 1.0, pan)
def ot(seq, t0, bt, v=0.24, b=1.2, leg=.88, pan=.08, third=None):   # the tune on the right hand
    for q, s, d in seq: put(horg([q] if third is None else [q, third(q)], d * bt * leg, v, b), t0 + s * bt, 1.0, pan)
NN12 = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']; SC = [0, 2, 4, 5, 7, 9, 11]
def below(q):   # the scale note a third below, in C
    i = NN12.index(q[:-1]); o = int(q[-1]); k = SC.index(i) if i in SC else 0; k2 = k - 2; return NN12[SC[k2 % 7]] + str(o - (1 if k2 < 0 else 0))
def oom(t0, bt, bars, v=.20, vb=.40, drum=.0):   # oom-pah: a plucked bass on the beat, organ chords between
    for j, (r, f5, ch) in enumerate(bars):
        a = t0 + j * 2 * bt; put(pizz(hz(r if j % 2 == 0 else f5), vel=vb, dur=.6), a, 1.0, -.05); og(ch, a + bt, bt * .45, v, .7, -.25)
        if drum: put(bdrum(drum * 1.5), a); put(tabor(drum * .8, False, j), a + bt, 1.0, .2); put(hat(drum * .32), a + bt * .5, 1.0, .3); put(hat(drum * .32), a + bt * 1.5, 1.0, .3)
C_, F_, G_, A_, D_, E_ = ('C2', 'G2', ['E4', 'G4', 'C5']), ('F2', 'C2', ['F4', 'A4', 'C5']), ('G2', 'D2', ['F4', 'G4', 'B4']), ('A2', 'E2', ['E4', 'A4', 'C5']), ('D2', 'A2', ['F4', 'A4', 'D5']), ('E2', 'B2', ['E4', 'G4', 'B4'])
# ---- the tune, in C: a bounce up, a question, and the way home (4 beats each)
T1 = [('G4', 0, .5), ('A4', .5, .5), ('C5', 1, .75), ('E5', 1.75, .25), ('D5', 2, .5), ('C5', 2.5, .5), ('A4', 3, .9)]
T2 = [('G4', 0, .5), ('A4', .5, .5), ('C5', 1, .75), ('D5', 1.75, .25), ('E5', 2, .9), ('G5', 3, .5), ('E5', 3.5, .45)]
T3 = [('F5', 0, .5), ('E5', .5, .5), ('D5', 1, .75), ('C5', 1.75, .25), ('A4', 2, .5), ('B4', 2.5, .5), ('C5', 3, .9)]
TM = [('G4', 0, .5), ('G#4', .5, .5), ('C5', 1, .75), ('D#5', 1.75, .25), ('D5', 2, .5), ('C5', 2.5, .5), ('G#4', 3, .9)]   # the same tune, worried
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
# 1. the wind-up, the pitch, the long way down
[og(['C5', 'E5'][j % 2:][:1] + ['G4'], .02 + .10 * j, .09, .22 + .02 * j, 1.2) for j in range(5)]; og(['C4', 'G4', 'C5', 'E5'], .56, .34, .34, 1.3); put(pizz(hz('C2'), vel=.5, dur=.7), .56); put(cymbal(.16, 1.2), .58, 1.0, .3)
[put(horg([hz(q)], .115, .16 + .012 * j, 1.0), .98 + .128 * j, 1.0, -.2 + .03 * j) for j, q in enumerate(['G3', 'C4', 'D#4', 'F#4', 'G4', 'C5', 'D#5', 'F#5', 'G5', 'C6', 'D#6', 'F#6'])]; put(filt(tremolo(['C3', 'F#3', 'A3', 'D#4'], 1.5, 1.0, 12, 2200, .5, .05), 60, 4000), 1.0, .26); put(troll(hz('G2'), 1.45, .08, 1.0, 18), 1.05, .55); put(rev_cymbal(1.2, .30), 1.32)
# 2. the home team, with the organ at full stretch
q = .1875 * 2; oom(2.55, q / 1.0, [C_, A_], .24, .46, .20); ot(T1, 2.55, q, .34, 1.3, .88, .08, below); put(bdrum(.5), 2.55)
# 3. bonk
put(horg(['C5', 'C#5', 'F#5'], .22, .40, 1.3), 4.32); [put(horg([hz('G5') * 2 ** (-(j * 1.4) / 12)], .09, .24 - .018 * j, 1.0), 4.44 + .06 * j, 1.0, .1) for j in range(8)]
# 4. a slow waltz for a hot dog
cel([('E5', 0, .8), ('G5', 1, .7), ('D6', 2, .8), ('C6', 3, .7), ('A5', 4, .7), ('B5', 5, .6)], 4.98, .24, .24); sq(['C3', 'G3', 'E4', 'A4'], 4.95, 1.45, .30, .2, .15, 1700); og(['C3', 'G3', 'E4'], 4.95, 1.40, .13, .4); put(pizz(hz('C2'), vel=.36, dur=1.0), 4.97); put(pizz(hz('A1'), vel=.36, dur=1.0), 5.69)
# 5. the ballpark from above
put(cymbal(.24, 1.8), 6.42, 1.0, .2); put(timp(hz('F2'), .42), 6.42); og(['F3', 'C4', 'F4', 'A4', 'C5'], 6.42, .68, .34, 1.2); og(['G3', 'D4', 'G4', 'B4', 'D5'], 7.14, .70, .36, 1.3); sq(['F2', 'C3', 'A3', 'F4'], 6.42, .74, .34, .06, .1, 2400); sq(['G2', 'D3', 'B3', 'G4'], 7.14, .74, .36, .06, .1, 2600); tune(horn, [('C4', 0, 1), ('F4', 1, .5), ('A4', 1.5, .5), ('B4', 2, 1), ('D5', 3, .8)], 6.42, .30, .36); hrp(['F4', 'A4', 'C5', 'F5', 'A5', 'C6'], 6.44, .06, .16)
# 6. a night at the game
q = .3375; oom(7.90, q, [C_, C_, F_, C_], .20, .42, .12); ot(T1 + plus(T2, 4), 7.90, q, .27, 1.1, .88, .1); [put(snap(.10), 7.90 + q * (2 * j + 1), 1.0, .35) for j in range(4)]
# 7. enter the lion: a strut
q = .2875; drums(10.60, 12.90, 16, 'b.s.b.srb.s.brsS', .19); br([('C3', 0, .8), ('C3', 1.5, .4), ('D#3', 2, .8), ('F3', 3, .8), ('G3', 4, .5)], 10.60, q, .40, -.2); bs([(0, 'C2'), (1, 'G2'), (2, 'D#2'), (3, 'F2'), (4, 'G2')], 10.60, q, .46, .5); og(['C4', 'D#4', 'G4'], 10.60 + q, .12, .22, 1.2, .2); og(['C4', 'F4', 'A4'], 10.60 + 3 * q, .12, .22, 1.2, .2)
put(brass(['C4', 'E4', 'G4'], .16, .46, .02, .05, 3000), 11.76); put(brass(['C4', 'E4', 'G4', 'C5'], .92, .60, .03, .25, 3200), 11.94); put(cymbal(.34, 1.6), 11.94, 1.0, .25); put(timp(hz('C2') * 2, .5), 11.94); og(['C4', 'E4', 'G4', 'C5', 'E5'], 11.94, .86, .32, 1.4, .1)
# 8. hot dogs away: the tune at a gallop
q = .20; oom(12.90, q, [C_, F_, C_, G_, C_, G_], .22, .44, .17); ot(T1 + plus(T3, 4), 12.90, q, .32, 1.3, .86, .1, below); [put(uke(hz(x), .3, .20), 14.50 + .09 * j, 1.0, .3) for j, x in enumerate(['G4', 'A4', 'B4', 'C5', 'D5', 'E5', 'F5', 'G5'])]; put(brass(['G3', 'B3', 'F4'], .5, .32, .04, .1, 2600), 14.72)
# 9. time slows; it lands; the tune falls over
put(filt(tremolo(['C3', 'F#3', 'A3', 'D#4'], 1.36, 1.0, 9, 2000, .25, .04), 60, 3800), 15.32, .30); [put(horg([hz(x)], .16, .15 + .02 * j, .8), 15.42 + .18 * j, 1.0, -.2 + .06 * j) for j, x in enumerate(['C4', 'D#4', 'F#4', 'A4', 'C5', 'D#5', 'F#5'])]; put(rev_cymbal(.9, .30), 15.80)
put(bdrum(.7), 16.715); put(horg(['C4', 'C#4', 'F#4', 'B4'], .16, .42, 1.3), 16.72); wah('D#4', 'D4', 16.98, .24, .26); wah('C4', 'G#3', 17.22, .26, .26)
# 10. the eye clinic, and the bad news
[put(vibe(hz(x), 1.8, .15), 17.48 + .02 * k, 1.0, .3 - .12 * k) for k, x in enumerate(['C4', 'D#4', 'G4', 'D5'])]; [put(vibe(hz(x), 1.8, .14), 18.38 + .02 * k, 1.0, .3 - .12 * k) for k, x in enumerate(['G#3', 'C4', 'D#4', 'G4'])]; put(pizz(hz('C2'), vel=.36, dur=.9), 17.48); put(pizz(hz('G#1'), vel=.36, dur=.9), 18.38); tune(clar, [('G4', 0, 1), ('G#4', 1, .5), ('G4', 1.5, .5), ('D#4', 2, 1.2)], 17.85, .22, .45, .2)
sq(['C2', 'G2', 'D#3', 'C4'], 19.25, .95, .32, .25, .2, 1500); sq(['C2', 'F#2', 'D#3', 'A3'], 20.05, 1.0, .36, .06, .25, 1500); cel([('D#6', 0, .8), ('C6', 1, .7), ('A5', 2, .7), ('F#5', 3, .7), ('D#5', 4, .8)], 19.50, .16, .26, -.2); put(piano(hz('C2'), 2.0, .5), 20.03); put(cello_, 0) if False else None
# 11. so he sued: a march in a winter coat
q = .23; pz([('C3', 0, 1), ('G3', 1, .7), ('D#3', 2, .9), ('G3', 3, .7), ('G#2', 4, 1), ('D#3', 5, .7), ('G2', 6, 1), ('D3', 7, .7)], 21.10, .46, q); drums(21.10, 22.94, 16, 's.ssb.s.S.ssb.rs', .13); tune(bassoon, [('C3', 0, 1), ('D3', 1, .5), ('D#3', 1.5, .5), ('G3', 2, 1), ('G#3', 4, 1), ('G3', 5, .5), ('F3', 5.5, .5), ('G3', 6, 1.4)], 21.10, .32, q, -.2); put(timp(hz('G2'), .5), 22.06); [put(brass([hz(x)], .5, .30, .03, .2, 2300), 22.06) for x in ('G2', 'D3', 'G3')]
# 12. frozen in the air
put(filt(tremolo(['C4', 'D#4', 'F#4', 'B4'], 2.1, 1.0, 8, 3200, .3, .15), 120, 5000), 22.98, .22); [put(mar(hz(x), .20), 23.05 + .25 * j, 1.0, .3 * (-1) ** j) for j, x in enumerate(['C5', 'G4', 'D#5', 'G4', 'D5', 'G4', 'G#4', 'G4'])]; st(['C2', 'G2'], 22.98, 1.1, .30, .3, .2, 700); st(['B1', 'F#2'], 24.10, .95, .32, .1, .15, 700)
# 13. the learned friend for the Royals
q = .275; pz([('C3', 0, 1), ('E3', 1, .7), ('G3', 2, .8), ('E3', 3, .7), ('F3', 4, 1), ('A3', 5, .7), ('G3', 6, 1), ('B2', 7, .8)], 25.10, .46, q); tune(bassoon, tr(T1, -2) + [('B2', 4, .5), ('C3', 4.5, .5), ('D3', 5, .75), ('F3', 5.75, .25), ('E3', 6, .9), ('G3', 7, .8)], 25.10, .34, q, -.15); [put(woodblock(.13, 1000), 25.10 + q * (j + .5), 1.0, .35) for j in range(8)]; stab(['C4', 'E4', 'G4'], 25.10 + 3 * q, .22); stab(['D4', 'F4', 'G4'], 25.10 + 7 * q, .24)
# 14. the ballpark makes his point
q = .2875; oom(27.30, q, [C_, F_, G_, C_], .23, .44, .16); ot(T3 + plus(T2, 4), 27.30, q, .31, 1.25, .86, .1, below)
# 15. Jefferson City: the tune as a hymn
sq(['C2', 'G2', 'E3', 'C4', 'G4'], 29.60, .98, .36, .16, .15, 2200); sq(['F2', 'C3', 'A3', 'F4'], 30.55, .52, .36, .06, .1, 2200); sq(['G2', 'D3', 'B3', 'G4'], 31.06, .56, .36, .06, .1, 2200); tune(horn, [('G3', 0, .5), ('A3', .5, .5), ('C4', 1, 1), ('E4', 2, .5), ('D4', 2.5, .5), ('C4', 3, .5), ('D4', 3.5, .5)], 29.62, .36, .485); put(timp(hz('C2') * 2, .40), 29.62); put(bigben(hz('C4'), 2.6, .10), 29.70, 1.0, .4)
# 16. all rise
sq(['A1', 'E2', 'C3', 'A3'], 31.62, 1.15, .36, .2, .2, 1700); sq(['F1', 'C2', 'A2', 'F3'], 32.70, .98, .36, .1, .06, 1700); put(troll(hz('G2'), .95, .06, 1.0, 17), 32.72, .5); tune(horn, [('E3', 0, 1), ('A3', 1, 1), ('C4', 2, 1.3)], 31.90, .30, .42); put(timp(hz('C2') * 2, .62), 33.70); put(brass(['C3', 'G3', 'C4'], .30, .40, .02, .15, 2200), 33.70)
# 17. ordinary, ordinary, NOT ordinary
q = .33; creep(34.12, 5, q, ['C2', 'C2', 'G1'], .50, .10); [put(mar(hz(x), .30), a, 1.0, p) for x, a, p in (('G4', 34.77, -.3), ('C5', 34.82, -.3), ('G4', 35.12, 0), ('C5', 35.17, 0))]; put(horg(['F#3', 'G3', 'C#4'], .30, .40, 1.2), 35.93, 1.0, .2)
sq(['F2', 'C3', 'A3', 'E4'], 36.40, .92, .32, .18, .2, 2000); sq(['G2', 'D3', 'B3', 'F4'], 37.28, .78, .32, .08, .15, 2000); sq(['C2', 'G2', 'E3', 'C4'], 38.02, .84, .34, .06, .25, 2000); tune(clar, T3, 36.42, .27, .42, .2); pz([('F2', 0, 1), ('G2', 2, 1), ('C2', 3.8, 1)], 36.42, .42, .42)
# 18. back to trial, and a twist
q = .355; creep(38.92, 9, q, ['C2', 'G#1', 'G1'], .50, .11); tune(clar, TM, 38.92, .25, q, .2); tune(bassoon, [('C3', 4, .5), ('B2', 4.5, .5), ('D3', 5, .8), ('G#2', 6, .5), ('G2', 6.5, .5), ('B2', 7, .5), ('D3', 7.5, .5), ('F3', 8, .8)], 38.92, .32, q, -.2); put(filt(tremolo(['B3', 'D4', 'F4', 'G#4'], .62, 1.0, 12, 2600, .4, .02), 80, 4500), 41.55, .26)
put(horg(['C4', 'D#4', 'F#4', 'A4', 'C5'], .46, .44, 1.4), 42.22); put(timp(hz('C2') * 2, .6), 42.22); put(cymbal(.18, .8), 42.22, 1.0, .3)
# 19. twelve people and one form
sq(['C2', 'G2', 'D#3'], 42.92, 1.05, .34, .2, .2, 1400); sq(['G#1', 'D#2', 'C3', 'G#3'], 43.90, 1.10, .34, .1, .15, 1500); [put(pizz(hz(x), vel=.32), 42.95 + .256 * j, 1.0, .2 * (-1) ** j) for j, x in enumerate(['C3', 'G3', 'D#3', 'G3', 'G#2', 'D#3', 'C3', 'D#3'])]; put(field(.24), 42.95); put(field(.24), 43.97)
[put(tabor(.07 + .0045 * j, True, j), 44.98 + .068 * j, 1.0, .15) for j in range(33)]; put(filt(tremolo(['G3', 'C4', 'D4'], 2.15, 1.0, 11, 2400, .5, .05), 80, 4200), 45.0, .26); st(['G1', 'G2'], 44.98, 2.2, .32, .4, .05, 700); [put(mar(hz(x), .34), a, 1.0, .1) for x, a in (('G4', 45.66), ('D5', 46.08), ('G4', 46.80), ('D5', 47.20))]
put(timp(hz('C2') * 2, .5), 47.24); og(['C4', 'E4', 'G4', 'C5'], 47.24, .40, .30, 1.0); cel([('E6', 0, .7), ('G6', 1, .7), ('C7', 2, .8)], 47.26, .08, .22, .2)
# 20. six years in four seconds: the tune climbs a step for every model
Y = YEARS; RT = [('C2', ['E4', 'G4', 'C5']), ('D2', ['F4', 'A4', 'D5']), ('E2', ['G4', 'B4', 'E5']), ('F2', ['A4', 'C5', 'F5']), ('G2', ['B4', 'D5', 'G5']), ('A2', ['C5', 'E5', 'A5'])]
for j, a in enumerate(Y):
    b = Y[j + 1] if j < 5 else 51.86; r, ch = RT[j]; put(pizz(hz(r), vel=.46, dur=.6), a, 1.0, -.05); og(ch, a, .16, .28 + .015 * j, 1.1, .1); put(bdrum(.24), a); m = (a + b) / 2; put(pizz(hz(r) * 1.4983, vel=.36), m, 1.0, -.05); put(tabor(.13, False, j), m, 1.0, .2); [put(mar(hz(x), .20), a + (b - a) * k / 4, 1.0, .3) for k, x in enumerate([ch[0], ch[1], ch[2], ch[1]])]
sq(['C2', 'G2', 'E3', 'C4'], 47.72, 1.5, .24, .2, .2, 2000); sq(['F2', 'C3', 'A3', 'F4'], 49.2, 1.6, .28, .2, .2, 2200); sq(['G2', 'D3', 'B3', 'G4'], 50.7, 1.1, .32, .2, .1, 2400); put(swell_cym(.9, .20), 50.95)
# 21. sue, or laugh? the organ, warm and unhurried
q = .40; ot(T1, 51.88, q, .30, .9, .94, .08, below); og(['C3', 'G3', 'E4'], 51.88, .76, .15, .6, -.2); og(['A2', 'E3', 'C4'], 52.68, .76, .15, .6, -.2); put(pizz(hz('C2'), vel=.40, dur=.9), 51.88); put(pizz(hz('A1'), vel=.40, dur=.9), 52.68); sq(['C2', 'G2', 'E3', 'C4'], 51.88, .85, .24, .15, .2, 1900); sq(['A1', 'E2', 'C3', 'A3'], 52.68, .85, .24, .1, .2, 1900)
q = .36; ot(T3, 53.50, q, .32, 1.0, .92, .08, below); og(['F3', 'A3', 'D4'], 53.50, .64, .16, .6, -.2); og(['G3', 'B3', 'F4'], 54.22, .34, .16, .6, -.2); put(pizz(hz('F2'), vel=.42, dur=.9), 53.50); put(pizz(hz('G2'), vel=.42, dur=.9), 54.22); sq(['F2', 'C3', 'A3', 'D4'], 53.50, .74, .26, .1, .1, 2000); sq(['G2', 'D3', 'B3', 'F4'], 54.22, .46, .28, .06, .08, 2000)
put(pizz(hz('C2'), vel=.48, dur=1.2), 54.66); og(['C3', 'G3', 'C4', 'E4', 'G4', 'C5'], 54.66, 1.75, .30, .9); sq(['C2', 'G2', 'E3', 'C4', 'G4'], 54.66, 2.0, .32, .1, .5, 2200); hrp(['C4', 'E4', 'G4', 'C5', 'E5', 'G5', 'C6', 'E6'], 55.10, .10, .22, 1.8); cel([('G5', 0, .7), ('E6', 1, .8), ('C7', 2, .9)], 56.0, .16, .22, .2); put(glock(hz('C7'), 1.0, .5), 56.36, .10)
'''.replace('YEARS', repr(yt)).replace("; put(cello_, 0) if False else None", "")
P2 = P2.replace('48.4', '57.6').replace('FXENV = [(0, 1.3), (57.6, 1.3)]', 'FXENV = [(0, 1.0), (56.6, 1.0), (57.35, 0.0), (57.6, 0.0)]')
P3 = P3.replace('48.4', '57.6').replace('MENV = [(0, 1.0), (57.6, 1.0)]', 'MENV = [(0, 1.0), (54.9, 1.0), (55.15, 1.2), (56.6, 1.2), (57.4, 0.0), (57.6, 0.0)]').replace('v_db - 13 - m_db', 'v_db - 9.6 - m_db')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """OUT = [(-0.3, 17.45, 1), (21.1, 25.1, 1), (27.3, 31.6, 1), (51.85, 57.4, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # night air, city air
INS = [(17.45, 21.1, 1), (25.1, 27.3, 1), (31.6, 51.85, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)
