# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE LETTER FROM BATH: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in F. It grows out of one short call in the style of a mail coachman's post horn, built only from the notes such a
# horn can play. The call sets off in 1916 on horn and parlour piano, is handed from one decade's sound to the next while the letter lies
# under the floor, and comes out in 2021 on a soft synthesizer. When the letter is read at last, old and new play it together.
'''
SFX = open('nm/sfxlib.txt').read() + open('nm/train.txt').read() + r'''
def fire(d, vel=1.0, seed=3):   # a small coal fire: a soft roar and dry ticks
    r = np.random.default_rng(seed); n = int(d * SR); x = .5 * filt(r.standard_normal(n), 60, 420)
    for k in range(int(d * 9)): i = int(r.uniform(0, max(.01, d - .05)) * SR); m = min(int(.03 * SR), n - i); x[i:i + m] += r.uniform(.2, 1.1) * filt(r.standard_normal(int(.03 * SR)), 900, 6000)[:m] * np.exp(-tt(m) * 170)
    return vel * norm(x)
def brassflap(vel=1.0, seed=4):   # the sprung brass flap of a letterbox snapping shut, and its little rattle
    r = np.random.default_rng(seed); n = int(.5 * SR); t = tt(n); hit = lambda a, g: np.where(t >= a, g * np.exp(-np.maximum(0, t - a) * 46), 0) * (np.sin(2 * np.pi * 1420 * t) + .7 * np.sin(2 * np.pi * 2310 * t) + .4 * np.sin(2 * np.pi * 3770 * t)) + np.where(t >= a, g * np.exp(-np.maximum(0, t - a) * 120), 0) * filt(r.standard_normal(n), 500, 5200) * 1.2
    return vel * norm(sum(hit(a, g) for a, g in ((0, 1), (.055, .5), (.098, .26), (.13, .13))))
def hinge(d=.16, vel=1.0): n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(760 + 420 * t / d + 30 * np.sin(2 * np.pi * 60 * t)) / SR)) * np.sin(np.pi * t / d) ** .7
def slip(d, vel=1.0, seed=5, lo=900, hi=5200): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), lo, hi) * (.55 + .45 * np.sin(2 * np.pi * 7 * t + 1))) * np.sin(np.pi * t / d) ** .6   # paper sliding through a slot
def land(vel=1.0, seed=6): a = thud(1.0, seed, 190); b = paper(1.0, .16); n = max(len(a), len(b)); x = np.zeros(n); x[:len(a)] += .6 * low(a, 900); x[:len(b)] += .8 * b; return vel * norm(x)   # an envelope dropping on a pile
def tbell2(vel=1.0): n = int(.9 * SR); t = tt(n); return vel * norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((1568, 1, 5), (2370, .6, 7), (3920, .35, 11), (784, .3, 4))))   # the tram driver's foot gong
def tramr(d, vel=1.0, seed=3): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(filt(r.standard_normal(n), 60, 520) * (.8 + .2 * np.sin(2 * np.pi * 5 * t)) + .18 * np.sin(2 * np.pi * (168 + 10 * t) * t) + .12 * filt(r.standard_normal(n), 1400, 3000) * np.abs(np.sin(2 * np.pi * 2.1 * t)) ** 8)
def achoo(vel=1.0, seed=7): r = np.random.default_rng(seed); n = int(.62 * SR); t = tt(n); e = np.interp(t, [0, .14, .22, .25, .30, .46, .62], [0, .28, .05, 1, .7, .12, 0]); return vel * norm(filt(r.standard_normal(n), 800, 5200) * e + .35 * filt(r.standard_normal(n), 250, 900) * e * (t > .22))
tw = lambda t0, t1, vol, seed, pan: [fx.add(lark(1.0, .5 + .5 * hsh(j, seed), seed + j), t0 + (t1 - t0) * (j + .6 * hsh(j, seed + 1)) / 3, vol * (.7 + .5 * hsh(j, seed + 2)), pan * (-1) ** j) for j in range(3)]
shoe = lambda t0, t1, dt, vol, seed=1, pan=0.0, f=2200: [fx.add(low(soft(1.0, seed + j), f), t0 + dt * j, vol * (.8 + .4 * hsh(j, seed)), pan + .06 * (-1) ** j) for j in range(int((t1 - t0) / dt) + 1)]
tick = lambda t0, t1, dt, vol, pan=0.0, f=(1900, 1500), seed=5: [fx.add(tkk(1.0, f[j % 2], seed + j), t0 + dt * j, vol, pan) for j in range(int((t1 - t0) / dt) + 1)]
street = lambda t0, d, v: (fx.add(fade(low(walla(d, 21 + int(t0)), 1500), .1, .2), t0, v, -.35), fx.add(fade(low(walla(d, 31 + int(t0)), 1100), .1, .2), t0, v * .8, .4), clop(t0 + .1, t0 + d - .1, 3.1, v * 1.7, 11, .45))
# 1. posting it
street(0.0, 1.62, .012); fx.add(slip(.98, 1.0, 5), 0.0, .040, 0); fx.add(silk(.2, 1.0, 21), .05, .014, .2); fx.add(paper(1.0, .24), 1.00, .026, 0); fx.add(land(1.0, 6), 1.40, .050, .05); fx.add(low(thud(1.0, 9, 90), 420), 1.40, .030, 0)
# 2. through the door
fx.add(hinge(.15), 1.63, .012, 0); fx.add(slip(.40, 1.0, 7), 1.62, .046, 0); fx.add(brassflap(1.0), 2.06, .060, 0); [fx.add(paper(1.0, .13), a, v, p) for a, v, p in ((2.16, .018, -.1), (2.34, .022, .1), (2.52, .018, -.08))]; fx.add(land(1.0, 8), 2.735, .095, 0); fx.add(low(thud(1.0, 4, 80), 360), 2.74, .050, 0)
# 3. picked up off the mat
shoe(3.02, 3.24, .2, .028, 30, .3); fx.add(silk(.24, 1.0, 22), 3.3, .018, 0); fx.add(paper(1.0, .22), 3.64, .036, 0); fx.add(shaped(whoosh(.6, 1.0), [(0, .1), (.35, 1), (.6, 0)]), 3.66, .022, 0); fx.add(paper(1.0, .2), 4.3, .012, .1)
# 4-5. Bath
street(4.74, 3.6, .017); fx.add(fade(tramr(1.9, 1.0), .15, .5), 4.7, .034, -.1); fx.add(tbell2(1.0), 5.02, .020, -.1); fx.add(tbell2(1.0), 5.26, .024, -.1); [fx.add(low(boot(1.0, 50 + j), 1700), 4.84 + .36 * j, .026, .35 * (-1) ** j) for j in range(5)]; fx.add(low(wheels(1.5, 1.0, 4), 800), 4.8, .020, .5)
fx.add(bigben(349.2, 2.6, 1.0), 5.72, .012, .2); fx.add(bigben(293.7, 2.6, 1.0), 6.42, .010, .2); fx.add(paper(1.0, .2), 6.40, .022, -.1); fx.add(silk(.2, 1.0, 24), 6.34, .018, -.1); fx.add(tbell2(1.0), 7.9, .006, -.6)
# 6. the mail train
fx.add(whistle(.62, 1.0), 8.40, .020, -.3); fx.add(whistle(.24, 1.0, (440, 554, 659, 830), 9), 10.62, .012, .3); fx.add(fade(rails(2.75, 1.0), .08, .12), 8.36, .040, 0); chuffs(8.4, 11.05, .165, .034, 0); fx.add(shaped(whoosh(.5, 1.0), [(0, .1), (.15, 1), (.5, 0)]), 8.3, .030, 0); fx.add(shaped(whoosh(1.2, 1.0), [(0, .1), (.7, 1), (1.2, 0)]), 9.8, .016, .2)
# 7. the sorting office
_hall = lambda t0, d, v, seed: (fx.add(fade(low(walla(d, seed), 1300), .1, .2), t0, v, .3), [fx.add(low(stampx(1.0), 1500), t0 + a * d, v * 1.7, p) for a, p in ((.12, -.6), (.37, .6), (.55, -.5), (.83, .7))], [fx.add(paper(1.0, .15), t0 + a * d, v * 1.1, p) for a, p in ((.05, .5), (.3, -.5), (.68, .4))])
_hall(11.12, 3.1, .013, 41); fx.add(silk(.2, 1.0, 25), 11.34, .014, -.1); fx.add(stampx(1.0), 11.86, .150, 0); fx.add(low(thud(1.0, 5, 100), 500), 11.86, .070, 0); fx.add(low(rattle(.2, 1.0, 5), 1800), 11.88, .012, .2)
# 8. a parcel, a nudge, a gap in the boards
fx.add(low(scrape(.52, 1.0, 9), 2400), 12.5, .060, 0); fx.add(low(tap(1.0), 900), 13.0, .030, .1); fx.add(slip(.16, 1.0, 9), 12.92, .034, .1); [fx.add(paper(1.0, .12), a, v, p) for a, v, p in ((13.1, .020, .2), (13.3, .022, 0), (13.5, .020, .15))]; fx.add(slip(.30, 1.0, 11, 700, 3600), 13.72, .050, .05); fx.add(low(land(1.0, 9), 700), 14.10, .046, 0)
# 9. a hundred and five years under the floor
tick(14.4, 18.3, .27, .012, .0); fx.add(fade(low(room(4.1, 8)[:int(4.1 * SR)], 300), .1, .2), 14.33, .020, 0)
for j, a in enumerate((14.74, 15.28, 15.82, 16.36, 16.9, 17.44)): fx.add(shaped(whoosh(.34, 1.0), [(0, .2), (.16, 1), (.34, 0)]), a, .032, .3 * (-1) ** j); fx.add(low(thud(1.0, 20 + j, 110), 520), a + .29, .026, 0); shoe(a + .33, a + .45, .11, .018, 60 + j, .2, 700)
fx.add(low(typer(14.95, 15.25, 5, .006, .4) or silk(.05), 900), 14.95, .0001, 0); fx.add(low(slam(1.0), 900), 17.78, .036, .2); fx.add(fade(low(wind(.9, 1.0, 9, 300), 600), .1, .3), 17.6, .016, 0)
# 10. Crystal Palace, 2021
fx.add(fade(traffic(2.9, 1.0), .05, .2), 18.44, .020, .3); fx.add(fade(low(passby(1.5, 1.0), 2200), .02, .2), 18.3, .030, .2); tw(18.6, 21.0, .007, 5, -.5); fx.add(shaped(whoosh(1.6, 1.0), [(0, .2), (.9, 1), (1.6, 0)]), 18.6, .020, 0); shoe(19.3, 21.1, .52, .014, 70, -.5); fx.add(fade(low(walla(1.9, 61), 1700), .2, .2), 19.3, .010, -.4); fx.add(silk(.25, 1.0, 26), 19.5, .012, .2)
# 11. in with the day's post
fx.add(fade(traffic(2.6, 1.0, 5), .05, .15), 21.3, .010, -.3); tw(21.4, 23.7, .006, 9, .5); fx.add(paper(1.0, .25), 21.36, .026, 0); fx.add(silk(.25, 1.0, 27), 21.95, .016, .2); fx.add(hinge(.18), 22.22, .013, 0); fx.add(slip(.78, 1.0, 13), 22.28, .060, 0); fx.add(brassflap(1.0, 8), 23.14, .085, 0); fx.add(low(land(1.0, 12), 1200), 23.52, .030, 0)
# 12. the stamp
fx.add(fade(low(room(4.4, 9)[:int(4.4 * SR)], 700), .1, .2), 23.96, .006, 0); fx.add(paper(1.0, .22), 24.0, .026, 0); fx.add(shaped(whoosh(1.0, 1.0), [(0, .1), (.6, 1), (1.0, 0)]), 24.5, .016, 0); fx.add(silk(.25, 1.0, 28), 25.66, .018, .3); fx.add(clink(1.0, 9), 26.24, .020, .2); fx.add(ding(.5, 2637, .7), 27.0, .006, .1)
# 13-14. two friends, 1916
fx.add(fade(fire(2.7, 1.0, 3), .1, .15), 28.43, .014, -.5); tick(28.6, 31.0, .5, .010, .5, (1050, 880)); fx.add(paper(1.0, .3), 29.1, .018, -.1); fx.add(silk(.2, 1.0, 29), 29.62, .010, 0); fx.add(clink(1.0, 4), 30.2, .006, .5)
fx.add(fade(fire(2.9, 1.0, 8), .1, .15), 31.1, .014, .5); [fx.add(scribble(.16 + .1 * hsh(j, 3), 1.0, 60 + j), a, .024, .1) for j, a in enumerate((31.2, 31.46, 31.74, 32.04, 32.36, 32.66))]; fx.add(achoo(1.0), 32.90, .050, -.1); fx.add(silk(.2, 1.0, 30), 33.3, .016, -.1); fx.add(low(wind(2.9, 1.0, 12, 380), 700), 31.1, .008, -.4)
# 15-16. one problem
fx.add(fade(traffic(1.9, 1.0, 7), .05, .15), 33.97, .010, .3); tw(34.0, 35.6, .006, 14, -.5); fx.add(paper(1.0, .2), 34.1, .016, -.1); fx.add(fade(fire(1.2, 1.0, 5), .05, .3), 35.88, .012, -.5); tick(35.92, 37.75, .30, .020, .35, (1050, 880)); [fx.add(shaped(whoosh(.5, 1.0), [(0, .1), (.25, 1), (.5, 0)]), a, .022, p) for a, p in ((36.38, -.2), (36.98, .2))]
# 17-18. the people at the address
fx.add(fade(low(room(4.4, 12)[:int(4.4 * SR)], 800), .1, .2), 37.8, .006, 0); tw(38.0, 41.8, .003, 21, .6); fx.add(paper(1.0, .22), 37.9, .022, 0); fx.add(low(creak(.25, 1.0, 190, 6), 1400), 38.7, .010, 0); fx.add(silk(.25, 1.0, 31), 39.38, .022, .3); fx.add(paper(1.0, .24), 40.14, .026, 0); fx.add(silk(.3, 1.0, 32), 40.55, .016, -.2); fx.add(paper(1.0, .18), 41.3, .016, 0)
# 19. nobody can say
fx.add(fade(low(walla(2.9, 71), 1400), .1, .2), 42.24, .012, .3); fx.add(fade(low(wheels(2.8, 1.0, 9), 700), .1, .2), 42.26, .012, -.6); [fx.add(paper(1.0, .15), a, .011, p) for a, p in ((42.5, -.6), (43.0, .6), (43.9, -.5), (44.6, .6))]; fx.add(paper(1.0, .22), 42.34, .020, -.1); [fx.add(silk(.25, 1.0, 33 + j), a, .022, p) for j, (a, p) in enumerate(((43.3, 0), (43.55, -.3), (43.8, .3)))]
# 20. written then, read now
fx.add(fade(fire(1.6, 1.0, 11), .1, .1), 45.16, .010, .5); [fx.add(scribble(.13 + .07 * hsh(j, 3), 1.0, 90 + j), 45.2 + .165 * j, .036 * (.8 + .4 * hsh(j, 7)), -.1 + .03 * j) for j in range(8)]; fx.add(shaped(whoosh(.5, 1.0), [(0, .1), (.28, 1), (.5, 0)]), 46.5, .026, 0); fx.add(paper(1.0, .2), 46.9, .020, 0)
# 21. over London
fx.add(fade(wind(2.3, 1.0, 14, 420), .1, .3), 47.5, .020, 0); fx.add(fade(low(traffic(2.3, 1.0, 9), 900), .1, .3), 47.5, .014, .3); tw(47.6, 49.5, .007, 31, .5); fx.add(paper(1.0, .2), 47.7, .014, 0); fx.add(silk(.2, 1.0, 40), 48.55, .012, 0)
# 22-23. too late ... and round again
fx.add(fade(traffic(3.8, 1.0, 11), .1, .3), 49.7, .012, -.3); tw(49.8, 52.6, .006, 41, -.5); tick(49.8, 51.8, .25, .016, .2, (2600, 2200)); shoe(50.0, 51.7, .55, .010, 80, .5); fx.add(slip(.98, 1.0, 15), 51.95, .048, 0); fx.add(paper(1.0, .22), 52.96, .024, 0); fx.add(land(1.0, 14), 53.28, .070, .05); fx.add(low(thud(1.0, 9, 90), 420), 53.28, .040, 0)
'''
LIB = open('muslib.txt').read()
MUS = LIB + open('nm/muslib2.txt').read() + open('nm/ins2.txt').read() + r'''
def phorn(f, d, v=.2):   # a small brass post horn: bright, a little thin, with a breath of a start
    n = int((d + .10) * SR); t = tt(n); fr = f * (1 - .03 * np.exp(-t / .018)) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - .2) / .3, 0, 1)); ph = 2 * np.pi * np.cumsum(fr) / SR; b = .5 + .5 * np.exp(-t / .12)
    x = sum(np.sin(k * ph) * a * b ** (k * .22) for k, a in ((1, 1), (2, .72), (3, .5), (4, .3), (5, .18), (6, .10))); return v * norm(x) * seg(n, .016, .11)
ph = lambda seq, t0, bt, v=.2, pan=-.15: [put(phorn(hz(a), d * bt, v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
pno = lambda seq, t0, bt, v=.3, pan=.05, dur=2.0: [put(piano(hz(a), dur, v), t0 + b * bt, 1.0, pan) for a, b, *d in seq]
cele = lambda seq, t0, bt, v=.2, pan=.12: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
vb = lambda seq, t0, bt, v=.16, pan=.2: [put(vibe(hz(a), 1.5, v), t0 + b * bt, 1.0, pan) for a, b, *d in seq]
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 24))
def comp(t0, n, bt, chs, v=.22, fn=piano):   # a parlour piano's left hand: bass note, then the chord
    for k in range(n):
        c = chs[k * len(chs) // n]; put(fn(hz(c[0]), 1.0, v * 1.15) if k % 2 == 0 else np.zeros(8), t0 + bt * k, 1.0, -.1)
        if k % 2: [put(fn(hz(x), .8, v * .55), t0 + bt * k, 1.0, -.05 + .05 * i) for i, x in enumerate(c[1:])]
CALL = [('C5', 0, .42), ('F5', .5, .42), ('A5', 1, .85), ('F5', 2, .42), ('C5', 2.5, .42), ('F5', 3, 1.0)]       # the call: only notes a plain horn can play
ANS = [('A5', 0, .42), ('G5', .5, .42), ('F5', 1, .42), ('D5', 1.5, .42), ('C5', 2, .42), ('E5', 2.5, .42), ('F5', 3, 1.0)]
dn = lambda seq: tr(seq, -1)
Fm_, Dm_, Gm_, C7_, Bb_ = ('F2', 'A3', 'C4', 'F4'), ('D2', 'A3', 'D4', 'F4'), ('G2', 'A#3', 'D4', 'G4'), ('C2', 'A#3', 'E4', 'G4'), ('A#1', 'A#3', 'D4', 'F4')
# 1. the letter sets off
q = 1.62 / 4; put(timp(hz('F2'), .6), 0); put(cymbal(.16, 1.2), 0, 1.0, .2); ph(dn(CALL), 0.0, q, .26); comp(0.0, 4, q, [Fm_, C7_], .24); [put(pizz(hz(x), vel=.20), q * j, 1.0, .25) for j, x in enumerate(['F3', 'C4', 'A3', 'C4'])]
# 2. ... and falls out of a door a century later
[put(harp(hz(x), 1.4, .17), 1.66 + .095 * j, 1.0, .5 - .1 * j) for j, x in enumerate(['C6', 'A#5', 'G5', 'F5', 'D5', 'C5', 'A#4', 'G4', 'E4', 'C4', 'A#3'])]; put(pad(['C3', 'G3', 'A#3', 'E4'], 1.1, .8, .2, .2), 1.62, .22); put(timp(hz('F2'), .9), 2.74); put(ub(hz('F2'), 1.0, .42), 2.74); st(['F2', 'C3', 'A3'], 2.74, .6, .24, .012, .4, 1500)
# 3. how is that possible?
put(pad(['D3', 'A3', 'E4', 'G4'], 1.7, .8, .3, .3), 3.04, .26); cele([('A5', 0, .5), ('E5', .5, .5), ('G5', 1, .5), ('D5', 1.5, .5), ('E5', 2, 1.2)], 3.1, .33, .24); vb([('D4', 0), ('A4', 1), ('E5', 2)], 3.1, .33, .14); put(rev_cymbal(.8, .22), 3.98)
# 4-5. Bath, 1916: a parlour piano, a tuba, a horn
q = 3.6 / 8; put(cymbal(.20, 1.4), 4.74, 1.0, .2); put(timp(hz('F2'), .6), 4.74); comp(4.74, 8, q, [Fm_, Dm_, Gm_, C7_], .26); pno(CALL, 4.74, q, .30); pno(ANS, 4.74 + 4 * q, q, .28); [put(tuba(hz(x), q * .8, .26), 4.74 + q * j, 1.0, -.2) for j, x in enumerate(['F2', 'C2', 'D2', 'A1', 'G1', 'D2', 'C2', 'E2'])]; ph(dn([('C5', 0, .4), ('F5', .5, .4), ('A5', 1, .9)]), 4.74, q, .16); [put(brush(.07), 4.74 + q * (j + .5), 1.0, .2) for j in range(8)]
# 6. the mail train
q = 2.78 / 8; [put(snr(.05 if j % 2 else .09, 30 + j, .09), 8.34 + q / 2 * j, 1.0, .15) for j in range(16)]; [put(ub(hz(x), q * .7, .38), 8.34 + q * j) for j, x in enumerate(['F2', 'C2', 'F2', 'A2', 'A#2', 'D2', 'C2', 'E2'])]; ost(8.34, 11.10, ['F2', 'F2', 'A#2', 'C3'], q / 2, .15, .5); fd(up([('C5', 0, .9), ('F5', 1, .9), ('A5', 2, .9), ('C6', 3, .9), ('D6', 4, .45), ('C6', 4.5, .45), ('A#5', 5, .45), ('A5', 5.5, .45), ('G5', 6, .9), ('E5', 7, .8)]), 8.34, .17, q); ph(dn(CALL), 8.34, q, .22)
# 7. but somehow ...
q = 1.48 / 4; creep(11.12, 4, q, ['D2', 'D2', 'C#2', 'C#2'], .30); tune(bassoon, [('D3', 0, .4), ('F3', .5, .4), ('A3', 1, .8), ('G#3', 2, .4), ('G3', 2.5, .4), ('E3', 3, .8)], 11.12, .30, q, .2); put(timp(hz('D2'), .5), 11.86)
# 8. ... it slips away
[put(celesta(hz(x), 1.2, .20), 12.98 + .10 * j, 1.0, .3 - .06 * j) for j, x in enumerate(['A5', 'G#5', 'F5', 'D5', 'C#5', 'A4', 'G#4'])]; put(tremolo(['D3', 'G#3', 'B3'], 1.3, .17, 10, 1400, .3, .2), 12.62); put(pizz(hz('A3'), vel=.28), 12.62); put(pizz(hz('C#4'), vel=.24), 12.9); put(timp(hz('D2'), .9, 2.2), 14.12); put(boom(1.6, 1.0), 14.12, .22)
# 9. the years go by overhead: each decade gets one bar of the call in its own sound
put(pad(['D2', 'A2', 'D3'], 4.0, .9, .4, .5), 14.33, .26); S9 = [14.38, 15.00, 15.56, 16.10, 16.64, 17.18]
pno([('D4', 0), ('F4', .13), ('A4', .26)], S9[0], 1.0, .30); [put(bjo(hz(x), .3, .26), S9[1] + .1 * j, 1.0, .2) for j, x in enumerate(['A4', 'D5', 'F5', 'A5'])]; [put(mt(hz(x), .11, .30), S9[2] + .12 * j, 1.0, -.1) for j, x in enumerate(['G4', 'A#4', 'D5', 'G5'])]; [put(snr(.07, 70 + j, .09), S9[2] + .12 * j, 1.0, .2) for j in range(4)]
vb([('A4', 0), ('C#5', .1), ('E5', .2), ('G5', .3)], S9[3], 1.0, .26); [put(organ([x], .11, .20, .06), S9[4] + .13 * j, 1.0, .1) for j, x in enumerate(['D5', 'F5', 'A5', 'F5'])]; [put(syn(hz(x), .12, .26, 2400), S9[5] + .065 * j, 1.0, .2 * (-1) ** j) for j, x in enumerate(['A#3', 'D4', 'F4', 'A#4', 'D5', 'F5', 'A#5'])]; put(kick(.34), S9[5]); put(snap(.16), S9[5] + .26)
[put(ub(hz(x), .5, .34), a) for a, x in zip([14.34] + S9[1:], ('D2', 'D2', 'G2', 'A2', 'D2', 'A#1'))]; pno([('C5', 0), ('F5', .2)], 17.86, 1.0, .20, .1); put(pad(['A#2', 'F3', 'C4'], .9, .8, .2, .2), 17.74, .24)
# 10. 2021: the same call, on a soft synthesizer
q = 2.86 / 6; put(rev_cymbal(.6, .24), 17.84); pulse(18.44, 21.28, ['F2', 'F2', 'A#1', 'C2'], .24, 800, dr=.75, hats=.04); put(pad(['F2', 'C3', 'A3', 'E4'], 1.4, .8, .1, .2), 18.44, .30); put(pad(['A#1', 'F3', 'A3', 'D4'], 1.4, .8, .1, .2), 19.87, .30); vb(CALL, 18.44, q, .24); cele([('A5', 4, .5), ('C6', 4.5, .5), ('G5', 5, .9)], 18.44, q, .20)
# 11. in it goes
pulse(21.3, 23.0, ['D2', 'D2', 'G2', 'C2'], .22, 700, dr=.5, hats=.035); put(pad(['D2', 'A2', 'F3', 'C4'], 1.7, .8, .1, .2), 21.3, .28); cele([('D5', 0, .5), ('A5', .5, .5), ('F5', 1, .5), ('C6', 1.5, .5), ('D5', 2, .5), ('A5', 2.5, .5), ('G5', 3, .9)], 21.34, .42, .18); put(riser(.9, .25, 200, 2400), 22.24, .10); put(timp(hz('F2'), .8), 23.15); ph(dn([('C5', 0, .18), ('F5', .2, .18), ('A5', .4, .45)]), 23.22, 1.0, .22); put(ub(hz('F2'), .8, .38), 23.15)
# 12. look closer: a king, not a queen
q = 2.5 / 6; [put(pizz(hz(x), vel=.24 if j % 2 == 0 else .15), 23.96 + q / 2 * j, 1.0, .1) for j, x in enumerate(['D3', 'A3', 'F3', 'A3', 'D3', 'A3', 'C3', 'G3', 'E3', 'G3', 'C3', 'G3'])]; tune(clar, [('D4', 0, .45), ('F4', .5, .45), ('A4', 1, .9), ('C5', 2, .45), ('A4', 2.5, .45), ('G4', 3, 1.4), ('E4', 5, .8)], 23.96, .24, q, -.15)
br([('C4', 0, .18), ('C4', .2, .09), ('C4', .3, .09), ('F4', .4, .34), ('A4', .8, .34), ('C5', 1.2, .6)], 26.48, 1.0, .30, -.1, 2600); st(['F2', 'C3', 'A3'], 26.88, .8, .24, .05, .2, 1900); st(['A#1', 'D3', 'A#3', 'F4'], 27.68, .72, .24, .05, .2, 1900); put(timp(hz('F2'), .7), 26.88); put(timp(hz('A#1'), .7), 27.68); put(glock(hz('F6'), .9, .12), 27.34, 1.0, .3)
# 13. Katie: a slow parlour waltz
q = 2.67 / 6; [put(piano(hz(x), 1.2, v), 28.43 + q * j, 1.0, -.1) for j, (x, v) in enumerate((('F2', .26), ('A3', .14), ('C4', .14), ('D2', .26), ('A3', .14), ('D4', .14)))]; [put(piano(hz(x), 1.0, .12), 28.43 + q * j, 1.0, 0) for j, x in ((1, 'F4'), (2, 'F4'), (4, 'F4'), (5, 'F4'))]; fd([('C5', 0, .95), ('F5', 1, .95), ('A5', 2, .95), ('G5', 3, .95), ('F5', 4, .95), ('D5', 5, .95)], 28.43, .18, q, .2); pno([('C4', 0), ('F4', 1), ('A4', 2), ('G4', 3), ('F4', 4), ('D4', 5)], 28.43, q, .20)
# 14. Christabel: the same waltz, with a cold
q = 2.87 / 6; [put(piano(hz(x), 1.2, v), 31.1 + q * j, 1.0, -.1) for j, (x, v) in enumerate((('G2', .26), ('A#3', .14), ('D4', .14), ('C2', .26), ('A#3', .14)))]; [put(piano(hz(x), 1.0, .12), 31.1 + q * j, 1.0, 0) for j, x in ((1, 'G4'), (2, 'G4'), (4, 'E4'))]; tune(bassoon, [('G3', 0, .95), ('A#3', 1, .95), ('D4', 2, .95), ('C4', 3, .7)], 31.1, .32, q, -.15); put(pizz(hz('C4'), vel=.26), 33.30); put(pizz(hz('G3'), vel=.24), 33.62)
# 15. one problem
[put(pizz(hz(x), vel=v), a, 1.0, -.1) for x, a, v in (('A#2', 33.97, .36), ('A2', 34.42, .36), ('G#2', 34.84, .40))]; put(tremolo(['G#2', 'D3', 'F3'], .9, .17, 9, 1200, .08, .25), 34.84); put(timp(hz('G#1'), .6), 34.84); pno([('D5', 0), ('G#4', .3)], 35.1, 1.0, .18)
# 16. gone: the tune loses a note each time
pno([('C5', 0), ('F5', .2), ('A5', .4)], 35.90, 1.0, .26); pno([('C5', 0), ('F5', .2)], 36.52, 1.0, .20); pno([('C5', 0)], 37.12, 1.0, .18); put(pad(['D2', 'A2', 'F3'], 1.9, .8, .3, .4), 35.88, .24)
# 17-18. two people and no idea
q = 2.3 / 5; creep(37.8, 5, q, ['F2', 'D2', 'G2', 'C2', 'C2'], .28); vb([('A4', 0), ('C5', .5), ('F5', 1), ('E5', 2), ('D5', 2.5), ('B4', 3)], 37.8, q, .18); tune(clar, [('G4', 3.4, .3), ('B4', 3.8, .9)], 37.8, .20, q, -.2)
q = 2.14 / 5; creep(40.1, 5, q, ['D2', 'G2', 'C2', 'A1', 'C#2'], .28); vb([('F5', 0), ('E5', .5), ('C5', 1), ('D5', 2), ('F5', 2.5), ('G#5', 3)], 40.1, q, .18); tune(bassoon, [('D3', .5, .4), ('F3', 1, .4), ('G#3', 1.5, .9), ('G3', 3, .4), ('G#3', 3.5, .9)], 40.1, .28, q, .2)
# 19. a small official march that runs out of answers
q = 2.92 / 7; [put(tuba(hz(x), q * .7, .32), 42.24 + q * j, 1.0, -.2) for j, x in enumerate(['F2', 'C2', 'F2', 'C2'])]; [put(snr(.06, 80 + j, .10), 42.24 + q * (j + .5), 1.0, .2) for j in range(4)]; tune(clar, [('F4', 0, .4), ('A4', .5, .4), ('C5', 1, .4), ('A4', 1.5, .4), ('D5', 2, .4), ('C5', 2.5, .4), ('B4', 3, .8)], 42.24, .26, q, 0); wah('D4', 'C#4', 43.96, .34, .30); wah('B3', 'G#3', 44.38, .60, .30); put(pizz(hz('C2'), vel=.34), 44.9)
# 20. My dear Katie: the call, slowly, on the old piano ... and then on everything
q = .39; pno(dn(CALL)[:6], 45.18, q, .26, 0, 2.6); pno([('F2', 0), ('C3', .5), ('D3', 2), ('A#2', 3)], 45.18, q, .16, -.15, 2.4); put(pad(['A#2', 'F3', 'A3', 'D4'], 1.2, .9, .3, .2), 46.5, .30); hrp(['C4', 'E4', 'G4', 'A#4', 'C5', 'E5', 'G5', 'A#5', 'C6'], 46.90, .065, .16); put(rev_cymbal(.9, .30), 46.62); put(riser(.8, .2, 200, 2600), 46.7, .10)
# 21. 1916 and 2021 together
q = 2.2 / 5; put(timp(hz('F2'), .9), 47.5); put(cymbal(.34, 2.0), 47.5, 1.0, .2); ph(dn(CALL), 47.5, q, .26); pno(CALL, 47.5, q, .28); fd([('A5', 0, 1.9), ('C6', 2, .95), ('A5', 3, .95), ('G5', 4, .9)], 47.5, .17, q); st(['F2', 'C3', 'A3', 'F4'], 47.5, 1.25, .30, .05, .2, 2300); st(['A#1', 'D3', 'A#3', 'F4'], 48.82, .85, .30, .05, .15, 2300); pulse(47.5, 49.66, ['F2', 'F2', 'A#1', 'C2'], .17, 800, dr=.6, hats=.035); hrp(['F4', 'A4', 'C5', 'F5', 'A5', 'C6'], 47.5, .06, .14)
# 22. a hundred and seven years too late
q = 2.2 / 5; put(timp(hz('D2'), .6), 49.7); st(['D2', 'A2', 'F3', 'D4'], 49.7, .85, .26, .05, .2, 2000); st(['G2', 'D3', 'A#3', 'F4'], 50.58, .62, .26, .05, .15, 2000); st(['C2', 'G2', 'A#3', 'E4'], 51.24, .62, .26, .05, .15, 2000); pno([('A4', 0), ('D5', .5), ('F5', 1), ('D5', 2), ('A#4', 2.5), ('G4', 3), ('E5', 3.5), ('G5', 4)], 49.7, q, .24); cele([('F5', 1, .9), ('D5', 2, .9), ('E5', 3.5, .9)], 49.7, q, .15); [put(ub(hz(x), .5, .34), a) for x, a in (('D2', 49.7), ('G2', 50.58), ('C2', 51.24))]
# 23. and into the box again
q = 1.62 / 4; put(timp(hz('F2'), .7), 51.9); ph(dn(CALL)[:5], 51.9, q, .22); comp(51.9, 4, q, [Fm_, C7_], .20); st(['F2', 'C3', 'A3'], 51.9, .7, .22, .05, .2, 1800); st(['C2', 'G2', 'A#3', 'E4'], 52.7, .5, .22, .05, .1, 1800); put(timp(hz('F2'), .9, .4), 53.28); put(pizz(hz('F2'), vel=.40), 53.28)
'''
MUS = MUS.replace("fd(up([", "fd(([")
P2 = P2.replace('48.4', '53.6').replace('FXENV = [(0, 1.3), (53.6, 1.3)]', 'FXENV = [(0, 1.0), (53.4, 1.0), (53.6, 0.3)]')
P3 = P3.replace('48.4', '53.6').replace('v_db - 13 - m_db', 'v_db - 10.5 - m_db').replace('fx.y *= 2.5', 'fx.y *= 3.5')
i = P3.index('IN = [('); j = P3.index('amb = reverb'); P3 = P3[:i] + """OUT = [(-0.3, 1.62, 1), (4.74, 11.1, 1), (18.44, 23.96, 1), (33.97, 35.88, 1), (47.5, 54, 1)]; bed(air(70, 650), OUT, 0.0055, -0.35); bed(air(90, 1400), OUT, 0.0040, 0.35)   # open air
INS = [(1.6, 4.74, 1), (11.1, 18.44, 1), (23.96, 33.97, 1), (35.88, 47.5, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0040, -0.2)
""" + P3[j:]
P3 = P3.replace('fo = int(1.0 * SR)', 'fo = int(0.25 * SR)')
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)
