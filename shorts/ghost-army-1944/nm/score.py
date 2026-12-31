# writes body_main.py for this Short: shared synth helpers (parts.py) + this story's own effects, music and room tones
P1, P2, P3 = eval(open('nm/parts.py').read())
HEAD = '''# ================= THE GHOST ARMY: score and sound design =================
# Everything is synthesized here with numpy: no samples, no recordings, no existing music.
# The score is original, in D minor: a wartime march for strings, brass and field drums, haunted by a theremin that plays the "ghost" tune.
# When the files are opened the same march comes back in D major, slow and warm. Then the air goes out of the tank.
'''
SFX = open('nm/sfxlib.txt').read() + r'''
def tankrun(d, vel=1.0, seed=6, rate=15):   # a tank: a radial engine you feel, tracks slapping round, the odd squeal
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(31 * (1 + .03 * np.sin(2 * np.pi * .7 * t))) / SR; e = sum(np.sin(2 * np.pi * h * ph + h) / h ** .7 for h in (1, 2, 3, 4, 6)) * (.8 + .2 * np.sin(2 * np.pi * ph / 2)); x = norm(e) + .6 * norm(filt(r.standard_normal(n), 60, 420)) * (.7 + .3 * np.sin(2 * np.pi * rate / 3 * t))
    for k in range(int(d * rate)):
        i = int((k + .3 * r.random()) / rate * SR); m = min(int(.06 * SR), n - i); tm = tt(max(m, 0))
        if m > 0: x[i:i + m] += r.uniform(.25, .6) * (np.sin(2 * np.pi * r.uniform(380, 900) * tm) + .6 * np.sin(2 * np.pi * r.uniform(1500, 2600) * tm)) * np.exp(-tm * 95)
    for k in range(int(d * 1.6)):
        i = int(r.uniform(0, max(.05, d - .3)) * SR); m = min(int(.22 * SR), n - i); tm = tt(m); f = r.uniform(1100, 1700); x[i:i + m] += .13 * np.sin(2 * np.pi * np.cumsum(f * (1 + .1 * np.sin(2 * np.pi * 9 * tm))) / SR) * np.sin(np.pi * tm / (m / SR)) ** 2
    return vel * norm(x)
def rubber(d=.3, f0=300, f1=520, vel=1.0, seed=4):   # a thumb dragged over a tight balloon
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); f = np.interp(t, [0, d * .6, d], [f0, f1, f1 * .82]) * (1 + .03 * filt(r.standard_normal(n), 10, 60) / .05 * .2); ph = np.cumsum(f) / SR; x = 2 * (ph % 1) - 1; x = x * (.55 + .45 * np.sign(np.sin(2 * np.pi * 47 * t)))
    return vel * norm(filt(x, 250, 3000)) * np.minimum(1, t / .02) * np.clip((d - t) / .06, 0, 1)
def bump(vel=1.0, f=92, seed=3):   # an air-filled drum: something soft and hollow being knocked
    r = np.random.default_rng(seed); n = int(.4 * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-t * 26))) / SR) * np.exp(-t * 11) + .25 * filt(r.standard_normal(n), 200, 1500) * np.exp(-t * 50))
def compr(d, vel=1.0, f0=9, f1=13, seed=5):   # a small petrol air compressor
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); ph = np.cumsum(np.linspace(f0, f1, n)) / SR; p = np.exp(-(ph % 1) * 6); return vel * norm(filt(r.standard_normal(n), 70, 900) * p + .5 * np.sin(2 * np.pi * 8 * ph) * p + .12 * filt(r.standard_normal(n), 2500, 7000) * np.exp(-((ph + .5) % 1) * 14))
def airflow(d, vel=1.0, lo=900, hi=7000, seed=7): r = np.random.default_rng(seed); n = int(d * SR); return vel * norm(filt(r.standard_normal(n), lo, hi)) * seg(n, .03, .08)
def morse(txt, t0, dit, vol, f=690, pan=0.0):   # keyed tone from a field radio; returns the time it ends
    a = t0
    for ch in txt:
        if ch == ' ': a += 2 * dit; continue
        d = dit if ch == '.' else 3 * dit; n = int(d * SR); t = tt(n); x = (np.sin(2 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t)) * seg(n, .004, .006); fx.add(x, a, vol, pan); fx.add(tkk(1.0, 2100, 3), a, vol * .5, pan); fx.add(tkk(1.0, 1600, 5), a + d, vol * .3, pan); a += d + dit
    return a
def static(d, vel=1.0, seed=9): r = np.random.default_rng(seed); n = int(d * SR); x = filt(r.standard_normal(n), 500, 3200); return vel * norm(x * (.6 + .4 * np.abs(filt(r.standard_normal(n), 2, 14)) / .02).clip(0, 3))
def plane(d, vel=1.0, seed=4, f=54):   # a slow spotter plane going over
    r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); b = np.interp(t, [0, d], [1.05, .93]); ph = np.cumsum(f * b) / SR; x = sum(np.sin(2 * np.pi * h * ph + .7 * h) / h ** .55 for h in range(1, 9)) * (.75 + .25 * np.sin(2 * np.pi * ph / 3)); return vel * norm(filt(x, 60, 1400) + .25 * filt(r.standard_normal(n), 200, 2400))
def spoke(d, vel=1.0, rate=16): n = int(d * SR); x = np.zeros(n); [x.__setitem__(slice(int(k / rate * SR), min(n, int(k / rate * SR) + 500)), .8 * np.exp(-tt(min(n, int(k / rate * SR) + 500) - int(k / rate * SR)) * 900) * np.sin(2 * np.pi * 3100 * tt(min(n, int(k / rate * SR) + 500) - int(k / rate * SR)))) for k in range(int(d * rate))]; return vel * norm(x)
def reelhum(d, vel=1.0, seed=6): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(np.sin(2 * np.pi * 120 * t) + .5 * np.sin(2 * np.pi * 240 * t) + .5 * filt(r.standard_normal(n), 1800, 5200) * (.7 + .3 * np.sin(2 * np.pi * 7 * t)))
march_ = lambda t0, t1, dt, vol, seed=1, pan=0.0, n=3: [fx.add(low(boot(1.0, seed + 7 * j + k), 1800), t0 + dt * j + .035 * hsh(j * 5 + k, seed), vol * (.6 + .5 * hsh(j, seed + k)), pan + .5 * (hsh(k, 9) - .5)) for j in range(int((t1 - t0) / dt)) for k in range(n)]
pin_t = lambda j: 34.94 + .15 * j if j < 3 else 35.50 + .86 * ((j - 3) / 17) ** .9
horn_far = lambda d, seed: fade(low(tankrun(d, 1.0, seed), 520), .1, .15)
# 1. four men, one tank
march_(0.05, 2.0, .36, .030, 3); fx.add(rubber(.34, 250, 420, 1.0, 4), .12, .034, -.2); fx.add(bump(1.0, 84), .30, .090, 0); fx.add(rubber(.26, 330, 260, 1.0, 6), 1.02, .024, .3); fx.add(rubber(.22, 300, 460, 1.0, 8), 1.62, .020, -.2); fx.add(low(creak(.3, 1.0, 180, 21), 1500), .7, .012, .3); [fx.add(lark(1.0, .8, 3 + j), a, .006, p) for j, (a, p) in enumerate(((.4, .6), (1.5, -.6)))]
fx.add(shaped(whoosh(.5, 1.0), [(0, .2), (.18, 1), (.5, 0)]), 0.0, .034, 0)
# 2. two men with bicycles
march_(2.08, 3.3, .23, .036, 30, 0, 2); fx.add(spoke(.7, 1.0, 13), 2.10, .012, .5); fx.add(rubber(.24, 280, 400, 1.0, 9), 2.42, .024, .1); fx.add(gasp(5), 2.70, .036, -.3); fx.add(gasp(8), 2.86, .030, .3); fx.add(tbell(1.0), 3.02, .012, .4)
# 3. through the field glasses
fx.add(horn_far(1.2, 11), 3.34, .050, 0); fx.add(low(clack(1.0, 5), 2400), 3.36, .018, 0); fx.add(low(tap(1.0), 1500), 3.86, .012, .2)
# 4. he believes it
fx.add(silk(.25, 1.0, 61), 4.66, .016, 0); fx.add(low(clack(1.0, 8), 2000), 4.92, .022, 0); fx.add(gasp(11), 5.0, .020, -.1); fx.add(horn_far(1.1, 12), 4.46, .020, .2)
# 5. a finger in the armour
walkn(5.56, 6.2, 60, .026, .30); fx.add(rubber(.30, 240, 620, 1.0, 11), 6.34, .064, -.2); fx.add(bump(1.0, 72), 6.44, .080, -.2); [fx.add(rubber(.16, 420 - 40 * j, 340 - 40 * j, 1.0, 20 + j), 6.72 + .19 * j, .026 * .7 ** j, -.2) for j in range(3)]; fx.add(rubber(.2, 500, 300, 1.0, 15), 7.10, .018, -.2)
# 6. everybody off
fx.add(fade(motor(1.9, 15, 15, 1.0, 9), .05, .2), 7.66, .030, .3); walkn(7.7, 9.5, 70, .024, .42); [(fx.add(low(thud(1.0, 21 + k, 110), 900), a, .070, p), fx.add(low(creak(.2, 1.0, 210, 22 + k), 1500), a - .42, .014, p)) for k, (a, p) in enumerate(((8.12, .4), (8.92, .2)))]; fx.add(rattle(.3, 1.0, 4), 8.13, .012, .4); fx.add(flap(1.8, 1.0, 9), 7.7, .012, -.6); fx.add(walla(1.9, 31), 7.66, .010, .2)
# 7. eleven hundred of them
march_(9.6, 12.6, .30, .018, 90, 0, 4); fx.add(fade(walla(3.1, 33), .1, .2), 9.58, .018, -.1); fx.add(fade(motor(2.9, 17, 21, 1.0, 11), .2, .4), 9.7, .026, .3); fx.add(horn2(.16, 392, 1.0), 10.7, .010, .4); fx.add(flap(2.6, 1.0, 9), 9.6, .010, -.5)
# 8. artists, actors, sound men
[fx.add(scribble(.16, 1.0, 40 + j), 12.74 + .20 * j, .016, -.2) for j in range(4)]; fx.add(clink(1.0, 5), 13.36, .010, -.3); [fx.add(shaped(whoosh(.36, 1.0), [(0, .1), (.18, 1), (.36, .1)]), a, .026, p) for a, p in ((13.54, .2), (14.52, .2))]; fx.add(silk(.2, 1.0, 64), 14.06, .018, 0); fx.add(shaped(claps(.5, 1.0, 5, 60), [(0, .3), (.2, 1), (.5, 0)]), 14.10, .010, 0)
fx.add(reelhum(.85, 1.0), 14.74, .012, 0); fx.add(low(tankrun(.8, 1.0, 31), 1600), 14.86, .030, .1); fx.add(tkk(1.0, 1800, 9), 14.82, .024, 0)
# 9. the real thing
fx.add(shaped(tankrun(2.75, 1.0, 40), [(0, .55), (.5, .8), (1.4, 1), (2.2, .9), (2.75, .6)]), 15.58, .150, .2); fx.add(low(rattle(2.4, 1.0, 9), 2600), 15.7, .016, .4); fx.add(fade(low(wheels(2.7, 1.0, 14), 300), .05, .2), 15.6, .050, 0)
# 10. just add air
fx.add(fade(compr(1.8, 1.0), .03, .1), 18.3, .044, -.5); fx.add(shaped(airflow(1.5, 1.0), [(0, .4), (.3, 1), (1.1, .8), (1.5, 0)]), 18.3, .030, .2); [fx.add(rubber(.34, 180 + 50 * j, 300 + 80 * j, 1.0, 30 + j), 18.42 + .30 * j, .026, .2) for j in range(4)]; fx.add(bump(1.0, 110), 19.26, .070, .2); fx.add(popx(1.0, 300), 19.58, .034, .3); fx.add(rubber(.2, 520, 420, 1.0, 40), 19.66, .022, .3)
# 11. two men and a jeep
[fx.add(low(boot(1.0, 110 + j), 1900), 20.14 + .15 * j, .036, .3 * (-1) ** j) for j in range(7)]; [fx.add(bump(1.0, 130 + 10 * j), 20.24 + .27 * j, .026, 0) for j in range(4)]; fx.add(rubber(.2, 300, 420, 1.0, 44), 20.5, .018, 0)
# 12. on the wire
fx.add(reelhum(1.22, 1.0, 8), 21.22, .022, 0); fx.add(clack(1.0, 6), 21.46, .046, 0); fx.add(shaped(low(tankrun(.95, 1.0, 50), 2000), [(0, 0), (.25, .7), (.95, 1)]), 21.5, .060, 0); fx.add(static(.9, 1.0), 21.5, .006, 0); fx.add(fade(crickets(1.2, 1.0, 2), .05, .1), 21.2, .006, .5)
# 13. an army made of sound
fx.add(shaped(tankrun(2.0, 1.0, 60, 19), [(0, .8), (.8, 1), (1.6, 1), (2.0, .4)]), 22.43, .150, -.3); fx.add(shaped(tankrun(2.0, 1.0, 61, 12), [(0, .3), (1.0, 1), (2.0, .4)]), 22.45, .070, .5); march_(22.5, 24.3, .28, .020, 130, .3, 4); fx.add(fade(low(walla(1.9, 41), 1600), .2, .3), 22.5, .012, .4); fx.add(horn2(.2, 330, 1.0), 23.5, .010, .6); fx.add(boom(1.6, 1.0), 22.44, .070, 0)
# 14. dots and dashes
morse('-.. . -.-. --- -.--', 24.50, .052, .026, 690, -.3); morse('. -..- . .-. -.-. .. ... .', 24.62, .046, .013, 840, .4); fx.add(fade(static(2.0, 1.0, 4), .05, .1), 24.44, .010, .2); fx.add(paper(1.0, .16), 25.76, .014, .4)
# 15. somebody else's number
[fx.add(low(scrape(.07, 1.0, 50 + j), 2600), 26.54 + .09 * j, .014, 0) for j in range(3)]; fx.add(rip(1.0, 4), 26.90, .018, .1); fx.add(low(clink(1.0, 7), 3000), 27.30, .010, .4)
# 16. little flags
fx.add(oldphone(.34, 1.0), 27.90, .008, -.6); [fx.add(low(tap(1.0), 1500), a, v, .1) for a, v in ((28.02, .050), (28.42, .054), (28.86, .060))]; fx.add(gasp(21), 28.94, .014, .2)
# 17. across the river
fx.add(fade(wind(2.5, 1.0, 14, 380), .1, .2), 29.3, .026, 0); fx.add(horn_far(2.5, 70), 29.3, .046, .1); [fx.add(low(silk(.2, 1.0, 66 + j), 2200), 29.66 + .22 * j, .012, .3 * (-1) ** j) for j in range(3)]; fx.add(gasp(23), 30.02, .022, 0); fx.add(fade(low(crowd(1.15, 1.0, 12, .9), 700), .2, .2), 30.64, .010, 0)
# 18. laundry for men who don't exist
fx.add(flap(1.0, 1.0, 9), 31.84, .024, -.1); fx.add(fade(crackle(2.9, 1.0), .05, .3), 31.8, .022, .3); fx.add(silk(.22, 1.0, 71), 31.96, .014, -.2); fx.add(fade(low(walla(2.2, 45), 1500), .5, .3), 32.5, .010, .1); [fx.add(low(clink(1.0, 20 + j), 3600), 32.9 + .5 * j, .008, .4) for j in range(3)]; fx.add(shaped(whoosh(1.5, 1.0), [(0, 0), (.7, 1), (1.5, 0)]), 32.7, .018, 0)
# 19. pins in the map
[(fx.add(low(tap(1.0), 1900), pin_t(j), .030 + .010 * hsh(j, 4), -.35 + .035 * j), fx.add(tkk(1.0, 1500 + 60 * j, 80 + j), pin_t(j), .010, -.35 + .035 * j)) for j in range(21)]; fx.add(paper(1.0, .3), 34.74, .016, 0)
# 20. from above, it's all real
fx.add(shaped(plane(2.05, 1.0), [(0, .5), (.8, 1), (2.05, .55)]), 36.68, .070, -.1); fx.add(fade(wind(2.0, 1.0, 16, 600), .08, .15), 36.7, .030, .2); fx.add(shaped(whoosh(.5, 1.0), [(0, .2), (.2, 1), (.5, 0)]), 36.68, .034, 0)
# 21. the crazy part
fx.add(fade(wind(1.4, 1.0, 17, 300), .1, .1), 38.68, .008, 0); fx.add(silk(.2, 1.0, 74), 39.04, .010, .1)
# 22. secret
fx.add(silk(.2, 1.0, 75), 40.4, .012, 0); fx.add(stampx(1.0), 40.82, .150, 0); fx.add(boom(1.4, 1.0), 40.82, .070, 0); fx.add(low(rattle(.2, 1.0, 5), 1800), 40.84, .012, .2)
# 23. decades in a box
fx.add(slam(1.0), 41.34, .040, 0); [fx.add(tkk(1.0, 1400 if j % 2 else 1100, 90 + j), 41.42 + .11 * j, .020, .25 * (-1) ** j) for j in range(10)]; fx.add(fade(low(reelhum(1.15, 1.0, 12), 700), .05, .1), 41.36, .010, 0); fx.add(tkk(1.0, 5200, 6), 41.7, .006, -.3)
# 24. open it
fx.add(silk(.2, 1.0, 77), 42.8, .010, 0); fx.add(stampx(1.0), 43.20, .110, 0); fx.add(paper(1.0, .42), 43.60, .050, -.1); fx.add(paper(1.0, .25), 43.92, .020, .1)
# 25. Grandpa did what?
fx.add(fade(low(room(1.75, 44), 600), .1, .2), 44.2, .006); [fx.add(tkk(1.0, 1300 if j % 2 else 1050, 100 + j), 44.4 + .5 * j, .009, -.5) for j in range(3)]; fx.add(giggle(1.0, 54, 520), 45.18, .014, -.3); fx.add(paper(1.0, .14), 45.1, .010, 0)
# 26. out of the mist
march_(46.0, 47.55, .44, .030, 160, 0, 5); fx.add(lark(1.0, 1.2, 8), 46.2, .007, -.5)
# 27. masters of deception ... and out comes the plug
fx.add(bump(1.0, 80), 47.98, .040, .2); [fx.add(lark(1.0, 1.0, 11 + j), 47.7 + .9 * j, .006, .5 * (-1) ** j) for j in range(4)]; fx.add(popx(1.0, 260), 48.98, .060, .2)
fx.add(shaped(airflow(2.5, 1.0, 700, 6000, 9), [(0, .9), (.5, 1), (1.6, .55), (2.5, 0)]), 49.0, .050, .2); _n = int(1.9 * SR); _t = tt(_n); _f = np.interp(_t, [0, .5, 1.3, 1.9], [520, 430, 250, 140]) * (1 + .05 * np.sin(2 * np.pi * 19 * _t)); fx.add(norm(filt(2 * ((np.cumsum(_f) / SR) % 1) - 1, 200, 2200)) * np.interp(_t, [0, .05, 1.2, 1.9], [0, 1, .6, 0]), 49.02, .030, .2)
[fx.add(rubber(.3, 260 - 30 * j, 200 - 25 * j, 1.0, 50 + j), 49.5 + .42 * j, .018, .2) for j in range(4)]; fx.add(low(bump(1.0, 60), 500), 51.0, .050, .2); fx.add(giggle(1.0, 61, 300), 50.2, .008, .5)
'''
LIB = open('muslib.txt').read()
MUS = LIB + open('nm/muslib2.txt').read() + r'''
def ther(seq, t0, bt, v=.2, pan=.15, gl=.07, vib=.011):   # a theremin: one voice that never lets go of the note, only slides to the next
    T = max(b + d for _, b, d in seq) * bt; n = int((T + .25) * SR); t = tt(n); f = np.full(n, np.log2(hz(seq[0][0]))); a = np.zeros(n)
    for q, b, d in seq: i = int(b * bt * SR); f[i:] = np.log2(hz(q)); a[i:min(n, int((b + d) * bt * SR))] = 1.0
    k = max(2, int(gl * SR)); w = np.hanning(k); w /= w.sum(); f = np.convolve(np.pad(f, (k, k), mode='edge'), w, 'same')[k:-k]; a = np.convolve(np.pad(a, (k, k)), w, 'same')[k:-k]
    dv = np.convolve(np.pad((np.abs(np.gradient(f)) < 1e-7).astype(float), (4000, 4000), mode='edge'), np.ones(4000) / 4000, 'same')[4000:-4000]; ph = np.cumsum(2 ** f * (1 + vib * dv * np.sin(2 * np.pi * 5.7 * t))) / SR; x = np.sin(2 * np.pi * ph) + .30 * np.sin(4 * np.pi * ph) + .16 * np.sin(6 * np.pi * ph) + .05 * np.sin(8 * np.pi * ph)
    put(v * x / 1.3 * a * (1 + .12 * np.sin(2 * np.pi * 5.7 * t + 1) * dv), t0, 1.0, pan)
def snr(vel=1.0, seed=1, d=.16): r = np.random.default_rng(seed); n = int(d * SR); t = tt(n); return vel * norm(.8 * filt(r.standard_normal(n), 900, 8500) * np.exp(-t * 26) + .7 * np.sin(2 * np.pi * np.cumsum(205 * (1 + .4 * np.exp(-t * 60))) / SR) * np.exp(-t * 30)) * np.minimum(1, t / .0008)
def cad(t0, n, bt, v=.16, pan=.1, seed=1):   # a field-drum cadence, four beats to the bar
    P = ((0, 1), (.5, .35), (.75, .45), (1, .8), (1.5, .3), (1.75, .4), (2, .95), (2.25, .3), (2.5, .5), (2.75, .3), (3, .9), (3.25, .35), (3.5, .6), (3.625, .3), (3.75, .7))
    for k in range(int(np.ceil(n / 4))): [put(snr(v * g, seed + int(b * 8) + k), t0 + (4 * k + b) * bt, 1.0, pan) for b, g in P if 4 * k + b < n - .01]
def sroll(t0, t1, v0, v1, pan=.1): N_ = int((t1 - t0) * 24); [put(snr(v0 + (v1 - v0) * (j / N_) ** 1.5, 40 + j, .10), t0 + j / 24, 1.0, pan) for j in range(N_)]
def osti(t0, t1, roots, step, v=.16, b=1700):   # low strings, digging in: root root fifth root / octave root fifth flat-seventh
    k = 0; W = (0, 0, 7, 0, 12, 0, 7, 10); span = (t1 - t0) / len(roots)
    while t0 + k * step < t1 - .02:
        a = t0 + k * step; r = hz(roots[min(len(roots) - 1, int((a - t0 + 1e-6) / span))]); put(strings([r * 2 ** (W[k % 8] / 12)], step * 1.05, v * (1.25 if k % 4 == 0 else .85), .012, .05, b), a, 1.0, -.15); k += 1
plus = lambda seq, k: [(a, b + k, d) for a, b, d in seq]
cele = lambda seq, t0, bt, v=.2, pan=.1: [put(celesta(hz(a), max(.8, d * bt * 1.8), v), t0 + b * bt, 1.0, pan) for a, b, d in seq]
# ---- the march, and the ghost that walks behind it
M1 = [('D4', 0, .7), ('F4', .75, .25), ('A4', 1, .95), ('G#4', 2, .5), ('A4', 2.5, .5), ('D5', 3, .95)]
M2 = [('C5', 0, .7), ('A#4', .75, .25), ('A4', 1, .95), ('F4', 2, .5), ('E4', 2.5, .5), ('D4', 3, .95)]
GH = [('A4', 0, 1.0), ('D5', 1, .5), ('C#5', 1.5, .5), ('A#4', 2, .5), ('A4', 2.5, 1.5)]
WM = [('D4', 0, .7), ('F#4', .75, .25), ('A4', 1, .95), ('G4', 2, .5), ('A4', 2.5, .5), ('D5', 3, 1.4)]   # the same march, forgiven: D major
# 1. an army you can carry
q = .513; put(boom(1.8, 1.0), 0, .34); put(timp(hz('D2'), .9), 0); put(cymbal(.30, 1.8), 0, 1.0, .2); cad(0, 4, q, .20); osti(0, 2.05, ['D2', 'D2', 'A#1', 'A1'], q / 4, .17); br(M1, 0, q, .34, -.1, 3000); br([('D3', 0, 1.9), ('A#2', 2, .95), ('A2', 3, .95)], 0, q, .26, -.3, 1500); ther([('A5', .5, 1.4), ('G#5', 2, .5), ('A5', 2.5, 1.4)], 0, q, .11, .3)
# 2. what the French saw
q = 1.29 / 2.5; [put(pizz(hz(x), vel=.34), 2.05 + q * .5 * j, 1.0, -.1) for j, x in enumerate(['D2', 'A2', 'D3', 'A2', 'G#2'])]; tune(clar, [('D5', 0, .22), ('C#5', .25, .22), ('D5', .5, .4), ('F5', 1, .25), ('E5', 1.25, .25), ('G#4', 1.5, .9)], 2.07, .20, q, .15); [put(woodblock(.10, 700), 2.05 + q * (.25 + .5 * j), 1.0, .3) for j in range(4)]
# 3-4. what the enemy saw
put(tremolo(['D2', 'A2', 'D3', 'G#3'], 1.08, .34, 11, 1900, .1, .05), 3.34); osti(3.34, 4.44, ['D2', 'D#2'], .1375, .16); br([('D3', 0, .5), ('D#3', .55, .5)], 3.34, 1.0, .32, -.2, 1700); sroll(3.6, 4.42, .03, .16); put(timp(hz('D2'), .7), 3.34); put(timp(hz('D2'), .8), 4.46); st(['D2', 'A2', 'D3', 'F3', 'G#3'], 4.46, .42, .36, .02, .2, 2300); wah('A3', 'D3', 4.95, .52, .24); [put(pizz(hz(x), vel=.28), 4.98 + .14 * j, 1.0, .1) for j, x in enumerate(['A3', 'F3', 'D3', 'C#3'])]
# 5. it was called the Ghost Army
put(pad(['D2', 'A2', 'F3', 'C4'], 1.1, .8, .15, .3), 5.55, .30); put(pad(['A#1', 'F2', 'D3', 'A3'], 1.0, .8, .2, .2), 6.62, .30); ther([('A4', 0, .8), ('D5', .8, .7), ('F5', 1.5, .5), ('E5', 2.0, .4), ('A#4', 2.4, .4), ('A4', 2.8, 1.2)], 5.58, .52, .27, .1); [put(harp(hz(x), 1.4, .17), 5.60 + .13 * k, 1.0, -.4 + .05 * k) for k, x in enumerate(['D3', 'A3', 'D4', 'F4', 'A4', 'C5', 'D5', 'F5', 'A#3', 'D4', 'F4', 'A4', 'D5', 'F5'])]; put(timp(hz('D2'), .4), 5.55); [put(pizz(hz(x), vel=.30), 6.42 + .16 * j, 1.0, -.2) for j, x in enumerate(['D3', 'C#3'])]
# 6-7. Camp Forrest, 1944
q = .4183; cad(7.66, 12, q, .17); [put(bdrum(.42), 7.66 + 2 * q * j) for j in range(6)]; [put(ub(hz(x), q * .8, .40), 7.66 + q * j) for j, x in enumerate(['D2', 'A1', 'D2', 'A1', 'G2', 'D2', 'A2', 'A1', 'D2', 'F2', 'G2', 'A2'])]
[put(pizz(hz(x), vel=.17), 7.66 + q * (j + .5), 1.0, .25) for j in range(8) for x in ((['F3', 'A3'], ['F3', 'A3'], ['F3', 'A3'], ['F3', 'A3'], ['G3', 'A#3'], ['G3', 'A#3'], ['E3', 'C#4'], ['E3', 'G3'])[j])]
tune(clar, M1, 7.66, .22, q, .2); tune(clar, M2, 7.66 + 4 * q, .22, q, .2)
br([('F4', 0, .7), ('G4', .75, .25), ('A4', 1, .95), ('C5', 2, .5), ('D5', 2.5, .5), ('E5', 3, .9)], 7.66 + 8 * q, q, .34, -.1, 3200); st(['D2', 'A2', 'F3', 'D4'], 7.66 + 8 * q, 2 * q, .26, .1, .1, 2200); st(['A2', 'E3', 'C#4', 'G4'], 7.66 + 10 * q, 2 * q, .32, .08, .08, 2500); put(rev_cymbal(1.0, .30), 11.66); sroll(12.0, 12.66, .04, .18)
# 8. an artist, an actor, a man who collects sounds
put(cymbal(.22, 1.2), 12.68, 1.0, .2); put(harp(hz('D3'), 1.2, .24), 12.70); st(['D3', 'F#3', 'A3'], 12.70, .82, .15, .08, .1, 1700); tune(clar, [('A4', 0, .3), ('B4', .33, .3), ('C#5', .66, .3), ('D5', 1, .5), ('F#5', 1.6, .8)], 12.72, .22, .34, .15); [put(pizz(hz(x), vel=.22), 12.70 + .23 * j, 1.0, -.2) for j, x in enumerate(['D3', 'A2', 'F#3', 'A2'])]
[put(mt(hz(x), d, .20), 13.70 + a, 1.0, .1) for x, a, d in (('A4', 0, .12), ('A4', .16, .10), ('A4', .28, .10), ('D5', .42, .36))]; st(['D3', 'A3', 'D4', 'F#4'], 14.12, .36, .26, .03, .1, 2400); sroll(13.66, 14.08, .03, .12)
[put(vibe(hz(x), 1.2, .16), 14.72 + .15 * j, 1.0, .1) for j, x in enumerate(['G4', 'A#4', 'C#5', 'E5', 'G5'])]; put(tremolo(['A2', 'E3', 'G3', 'C#4'], .82, .20, 8, 1700, .1, .05), 14.74); put(riser(.7, .3, 200, 4000), 14.86, .10)
# 9. over thirty tons apiece
q = 2.7 / 6; osti(15.6, 18.28, ['D2', 'D2', 'A#1', 'A1'], q / 4, .22, 1500); [put(timp(hz(x), .8), 15.6 + q * j) for j, x in enumerate(['D2', 'D2', 'A2', 'D2', 'A#1', 'A1'])]; br([('D3', 0, .95), ('F3', 1, .95), ('G#3', 2, .5), ('A3', 2.5, .5), ('A#3', 3, .95), ('A3', 4, 1.8)], 15.6, q, .40, -.2, 2100); br([('D2', 0, 1.9), ('D2', 2, .95), ('A#1', 3, .95), ('A1', 4, 1.8)], 15.6, q, .34, -.3, 1100); [put(snr(.12 * g, 70 + j), 15.6 + q * j / 2, 1.0, .15) for j, g in enumerate((1, .5, 1, .5, 1, .5, 1, .5, 1, .6, 1, 1))]; put(cymbal(.32, 1.8), 15.6, 1.0, .2)
# 10. ... or 93 pounds
_n = int(1.0 * SR); _t = tt(_n); _f = 73.4 * 2 ** np.interp(_t, [0, .15, .85, 1.0], [0, .1, 1.9, 2.0]); _p = 2 * np.pi * np.cumsum(_f) / SR; put((np.sin(_p) + .6 * np.sin(2 * _p) + .3 * np.sin(3 * _p)) * seg(_n, .05, .06) * .22, 18.32, 1.0, -.1); ther([('D4', 0, .1), ('D5', .12, .55), ('A5', .7, .5), ('G#5', 1.25, .12), ('A5', 1.4, .4)], 18.34, 1.0, .20, .2, .22)
[put(pizz(hz(x), vel=.30), 18.32 + .165 * j, 1.0, -.2) for j, x in enumerate(['D2', 'E2', 'F2', 'G2', 'A2', 'B2', 'C#3'])]; put(glock(hz('D6'), .9, .12), 19.58, 1.0, .3); st(['D3', 'A3', 'F#4'], 19.56, .40, .22, .02, .1, 2300); put(timp(hz('D2'), .5), 19.26)
# 11. hup, hup, hup
[put(bassoon(hz(x), .12, .34), 20.12 + .27 * j) for j, x in enumerate(['D2', 'A2', 'D2', 'A2'])]; [put(pizz(hz(x), vel=.2), 20.12 + .27 * j + .135, 1.0, .25) for j, x in enumerate(['A3', 'F3', 'A3', 'C#4'])]; tune(clar, [('F5', 0, .4), ('E5', .5, .4), ('D5', 1, .4), ('C#5', 1.5, .4), ('E5', 2, .4), ('A4', 2.5, .4), ('D5', 3, .9)], 20.12, .19, .27, .15); [put(woodblock(.12, 760), 20.12 + .135 * j, 1.0, .3 * (-1) ** j) for j in range(8)]
# 12. on a spool of wire
put(pad(['D2', 'A2', 'F3'], 1.2, .8, .1, .2), 21.2, .28); put(riser(1.0, .4, 120, 3000), 21.46, .16); ther([('A4', 0, .55), ('A#4', .55, .65)], 21.26, 1.0, .16, .2); put(rev_cymbal(.9, .36), 21.54)
# 13. thousands who were never there
q = 1.98 / 4; put(boom(2.0, 1.0), 22.44, .40); put(cymbal(.40, 2.0), 22.44, 1.0, .2); osti(22.44, 24.40, ['D2', 'F2', 'A#1', 'A1'], q / 4, .22, 1700); br([('D3', 0, .95), ('F3', 1, .95), ('A#3', 2, .95), ('A3', 3, .95)], 22.44, q, .36, -.2, 2300); st(['D3', 'A3', 'D4', 'F4', 'A4'], 22.44, .96, .34, .05, .1, 2700); st(['A#2', 'F3', 'D4', 'A4'], 23.43, .48, .32, .05, .08, 2700); st(['A2', 'E3', 'C#4', 'A4'], 23.92, .48, .34, .05, .1, 2700); ther([('D5', 0, 1.0), ('F5', 1, .5), ('E5', 1.5, .5), ('D5', 2, .5), ('C#5', 2.5, .5), ('A4', 3, 1.0)], 22.46, q, .27, .15); [put(timp(hz('D2'), .7), 22.44 + q * j) for j in range(4)]; cad(22.44, 4, q, .14)
# 14. messages from nobody
q = .13; [put(syn(hz('D3'), .09, .15 * g, 1300), 24.44 + q * j, 1.0, -.2) for j, g in enumerate((1, 0, .5, .5, 1, .5, 0, .6, 1, 0, .5, .5, 1, .5, .6, 0)) if g]; [put(pizz(hz(x), vel=.26), 24.44 + .52 * j, 1.0, -.1) for j, x in enumerate(['D2', 'C2', 'A#1', 'A1'])]; tune(bassoon, [('A3', 0, .4), ('F3', .5, .4), ('G3', 1, .4), ('E3', 1.5, .4), ('F3', 2, .9), ('C#3', 3, .8)], 24.46, .22, .52, -.15); put(pad(['D3', 'F3', 'A3'], 1.9, .8, .2, .2), 24.44, .14)
# 15. borrowed numbers
[put(pizz(hz(x), vel=.28), 26.5 + .223 * j, 1.0, -.1) for j, x in enumerate(['D2', 'A2', 'D#2', 'A2', 'E2', 'A2'])]; tune(clar, [('D5', 0, .4), ('F5', .5, .4), ('E5', 1, .2), ('D#5', 1.25, .2), ('D5', 1.5, .4), ('A4', 2, .8)], 26.52, .19, .446, .15)
# 16. three little flags, three little shocks
put(tremolo(['D3', 'F3', 'G#3'], 1.40, .18, 10, 1700, .1, .05), 27.86); [(stab(ch, a, v), put(timp(hz('D2'), .5 + .12 * k), a)) for k, (ch, a, v) in enumerate(((['D3', 'G#3', 'D4'], 28.02, .26), (['D#3', 'A3', 'D#4'], 28.42, .30), (['E3', 'A#3', 'E4', 'G4'], 28.86, .36)))]
# 17. listening in the dark
put(tremolo(['D2', 'A2', 'D3', 'F3'], 1.25, .26, 9, 1300, .15, .1), 29.32); put(tremolo(['D#2', 'A#2', 'G3', 'C#4'], 1.18, .30, 11, 1700, .1, .05), 30.60); [put(field(.30 + .03 * j), 29.36 + .305 * j) for j in range(8)]; ther([('A4', 0, .9), ('G#4', .9, .4), ('A4', 1.35, .5), ('A#4', 1.9, .55)], 29.40, 1.0, .20, .2, .12); put(riser(1.1, .4, 150, 4500), 30.66, .16); br([('D3', 0, 1.1)], 30.62, 1.0, .24, -.2, 1400)
# 18. from eleven hundred to thirty thousand
q = 2.92 / 8; [put(ub(hz(x), q * .8, .34), 31.8 + q * j) for j, x in enumerate(['D2', 'A1', 'F2', 'A1', 'G1', 'D2', 'A1', 'A1'])]; [put(snr((.05 + .017 * j) * g, 90 + 4 * j + k), 31.8 + q * (j + b), 1.0, .1) for j in range(8) for k, (b, g) in enumerate(((0, 1), (.5, .6), (.75, .6)))]; tune(horn, [('D4', 0, 1.4), ('F4', 1.5, .5), ('A4', 2, 1.9)], 31.8, .26, q, -.15); st(['D3', 'A3', 'F4'], 31.8, 2 * q, .16, .15, .1, 1700); st(['F3', 'C4', 'A4'], 31.8 + 2 * q, 2 * q, .22, .12, .1, 2000); st(['G2', 'D3', 'A#3', 'D5'], 31.8 + 4 * q, 2 * q, .28, .10, .1, 2400); st(['A2', 'E3', 'C#4', 'E5'], 31.8 + 6 * q, 2 * q, .34, .08, .08, 2800); br([('A#4', 4, .95), ('D5', 5, .95), ('E5', 6, 1.8)], 31.8, q, .32, .1, 3200); put(rev_cymbal(1.2, .34), 33.5)
# 19. twenty times
q = .245; osti(34.72, 36.68, ['D2', 'C2', 'A#1', 'A1'], q / 2, .19, 1900); put(cymbal(.24, 1.2), 34.72, 1.0, .2); [put(pizz(hz(x), vel=.24), pin_t(j), 1.0, -.35 + .035 * j) for j, x in enumerate(['D3', 'E3', 'F3', 'G3', 'A3', 'A#3', 'C#4', 'D4', 'E4', 'F4', 'G4', 'A4', 'A#4', 'C#5', 'D5', 'E5', 'F5', 'G5', 'A5', 'A#5', 'C#6'])]; sroll(35.6, 36.66, .03, .18); br([('D3', 0, 1.9), ('C3', 2, 1.9), ('A#2', 4, 1.9), ('A2', 6, 1.9)], 34.72, q, .28, -.2, 1700)
# 20. an army seen from the air
q = 1.94 / 4; put(boom(2.0, 1.0), 36.7, .36); put(timp(hz('A#1'), .8), 36.7); put(cymbal(.42, 2.2), 36.7, 1.0, .2); st(['A#1', 'F2', 'D3', 'A#3', 'F4', 'D5'], 36.7, .95, .42, .05, .1, 2800); st(['C2', 'G2', 'E3', 'C4', 'G4'], 37.67, .47, .38, .05, .08, 2800); st(['D2', 'A2', 'F3', 'D4', 'A4'], 38.16, .44, .40, .05, .15, 2800); br([('F4', 0, .7), ('A#4', .75, .25), ('D5', 1, .95), ('E5', 2, .5), ('C5', 2.5, .5), ('D5', 3, 1.0)], 36.7, q, .36, .1, 3300); osti(36.7, 38.6, ['A#1', 'A#1', 'C2', 'D2'], q / 4, .16, 1800); cad(36.7, 4, q, .13)
# 21. the crazy part
put(pizz(hz('D2'), vel=.40), 38.70); ther([('A4', 0, .5), ('A#4', .5, .3), ('A4', .8, .42)], 38.76, 1.0, .18, .15, .10); put(pizz(hz('A2'), vel=.26), 39.16, 1.0, -.1); put(pizz(hz('G#2'), vel=.30), 39.46, 1.0, -.1); put(rev_cymbal(.8, .26), 39.98)
# 22-23. sealed, and shelved
put(tremolo(['D2', 'A2', 'C#3'], .72, .22, 9, 1200, .1, .05), 40.07); put(timp(hz('D2'), 1.0, 2.0), 40.82); st(['D2', 'G#2', 'D3', 'F3'], 40.82, .48, .42, .015, .25, 2100); br([('D2', 0, .5)], 40.82, 1.0, .40, -.2, 1500)
put(pad(['D2', 'A2', 'E3', 'F3'], 1.2, .8, .1, .2), 41.34, .30); cele([(x, j, 1) for j, x in enumerate(['A5', 'F5', 'E5', 'D5', 'C5', 'A4', 'G4', 'F4', 'E4', 'C#4'])], 41.42, .108, .20, 0); ther([('D5', 0, .5), ('A4', .5, .6)], 41.42, 1.0, .10, .3, .3)
# 24. declassified
st(['A2', 'E3', 'B3'], 42.52, .68, .20, .15, .1, 1700); put(timp(hz('A1'), .7), 43.20); st(['A2', 'E3', 'G3', 'C#4'], 43.20, .52, .30, .02, .1, 2200); hrp(['A3', 'C#4', 'E4', 'G4', 'A4', 'C#5', 'E5', 'G5', 'A5', 'C#6'], 43.60, .058, .20); put(rev_cymbal(.8, .24), 43.50); tune(horn, [('E4', 0, .45), ('A4', .5, .9)], 43.24, .24, .65, -.1)
# 25. now he can tell them
q = 1.76 / 4; st(['D2', 'A2', 'F#3', 'D4', 'A4'], 44.2, .90, .26, .12, .15, 1900); st(['G2', 'D3', 'B3', 'G4'], 45.08, .90, .26, .12, .15, 1900); tune(fiddle, WM, 44.22, .22, q, .1); [put(piano(hz(x), 1.6, .5), 44.2 + .22 * j, .22, -.1 + .03 * j) for j, x in enumerate(['D3', 'A3', 'D4', 'F#4', 'G3', 'B3', 'D4', 'G4'])]; cele([('A5', 0, 1), ('D6', 2, 1)], 44.22, .44, .10, .3)
# 26. artists, actors, engineers, sound men
q = 1.62 / 4; st(['B1', 'F#2', 'D3', 'B3', 'F#4'], 45.98, .80, .28, .10, .1, 2100); st(['A1', 'E2', 'C#3', 'A3', 'E4', 'G4'], 46.79, .80, .32, .08, .1, 2400); tune(horn, [('F#4', 0, .7), ('A4', .75, .25), ('B4', 1, .95), ('A4', 2, .5), ('G4', 2.5, .5), ('E4', 3, .9)], 45.98, .30, q, -.1); cad(45.98, 4, q, .10); [put(bdrum(.30), 45.98 + 2 * q * j) for j in range(2)]; put(rev_cymbal(.9, .30), 46.70); sroll(47.1, 47.58, .03, .13)
# 27. masters of deception
q = .42; put(cymbal(.36, 2.2), 47.6, 1.0, .2); put(timp(hz('D2'), .8), 47.6); st(['D2', 'A2', 'F#3', 'D4', 'A4'], 47.6, .82, .34, .06, .1, 2500); st(['G2', 'D3', 'B3', 'G4', 'D5'], 48.44, .58, .34, .06, .3, 2500); br(WM, 47.6, q, .36, .05, 3000); br([('D3', 0, 1.9), ('G2', 2, 1.4)], 47.6, q, .26, -.3, 1500); [put(bdrum(.36), 47.6 + 2 * q * j) for j in range(2)]
# ... and the plug
ther([('D5', 0, .22), ('A4', .5, .1), ('D4', 1.2, .1), ('A3', 1.62, .22)], 49.10, 1.0, .24, .15, .75, .02); tune(bassoon, [('D3', 0, .22), ('C#3', .26, .22), ('C3', .52, .22), ('B2', .78, .22), ('A#2', 1.04, .22), ('A2', 1.30, .55)], 49.12, .30, 1.0, -.15); [put(pizz(hz(x), vel=.18), 49.25 + .26 * j, 1.0, .2) for j, x in enumerate(['F#4', 'F4', 'E4', 'D#4', 'D4'])]
put(pizz(hz('A2'), vel=.34), 50.88, 1.0, -.1); put(pizz(hz('D2'), vel=.44), 51.06, 1.0, -.1); st(['D3', 'A3', 'F#4'], 51.06, .24, .20, .02, .25, 2200); put(glock(hz('D6'), .9, .13), 51.06, 1.0, .25); put(snr(.10, 7), 51.06, 1.0, .1)
'''
P2 = P2.replace('48.4', '51.6').replace('FXENV = [(0, 1.3), (51.6, 1.3)]', 'FXENV = [(0, 1.0), (50.6, 1.0), (51.45, 0.35), (51.6, 0.0)]')
P3 = P3.replace('48.4', '51.6').replace('MENV = [(0, 1.0), (51.6, 1.0)]', 'MENV = [(0, 1.0), (49.0, 1.0), (49.3, 1.3), (51.2, 1.3), (51.56, 0.0), (51.6, 0.0)]').replace('v_db - 13 - m_db', 'v_db - 10.5 - m_db')
i = P3.index('IN = [('); j = P3.index('amb = reverb')
P3 = P3[:i] + """OUT = [(-0.3, 4.46, 1), (5.55, 12.68, 1), (15.6, 24.42, 1), (26.5, 27.84, 1), (29.3, 34.72, 1), (36.7, 38.66, 1), (45.98, 51.4, 1)]; bed(air(70, 650), OUT, 0.0050, -0.35); bed(air(90, 1400), OUT, 0.0036, 0.35)   # open air
INS = [(4.46, 5.55, 1), (12.68, 15.6, 1), (24.42, 26.5, 1), (27.84, 29.3, 1), (34.72, 36.7, 1), (38.66, 45.98, 1)]; bed(air(60, 420), INS, 0.0050, 0.1); bed(room(DUR, 34)[:N], INS, 0.0036, -0.2)
""" + P3[j:]
open('body_main.py', 'w').write(HEAD + P1 + SFX + P2 + MUS + P3)
