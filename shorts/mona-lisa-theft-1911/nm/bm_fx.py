fx = Bus()
def fade(x, a=0.15, r=0.3): return x * seg(len(x), a, r)
def shaped(x, pts): return x * env_pts(pts, len(x))
def trotters(t0, t1, rate, g0, g1, pan, seed):   # a pair at the trot: iron on granite, two beats close together, fading as they go
    j = 0
    while t0 + j / rate < t1:
        at = t0 + j / rate; k = (at - t0) / (t1 - t0); g = g0 + (g1 - g0) * k
        fx.add(hoof(1.0, seed + j), at, g, pan); fx.add(hoof(0.8, seed + 50 + j), at + 0.045 + 0.02 * hsh(j, seed), g * 0.7, pan); j += 1
# ---- 1. hook: cloth, hands on gilt wood, four iron hooks, soft soles backing away, the turn of a head ----
fx.add(swish(0.8, 0.5, 3), 0.05, 0.012, 0.0); fx.add(thud(0.6, 4, 190), 0.60, 0.022, -0.3); fx.add(thud(0.6, 5, 200), 0.63, 0.020, 0.3); fx.add(creak(0.42, 1.0, 230, 6), 0.88, 0.022, 0.1)
fx.add(peghook(1.0, 7), 1.10, 0.034, -0.35); fx.add(peghook(0.9, 8), 1.17, 0.030, 0.35); fx.add(peghook(0.8, 9), 1.30, 0.022, -0.3); fx.add(peghook(0.8, 10), 1.36, 0.022, 0.3)
for j, at in enumerate([1.52, 1.90, 2.26]): fx.add(footstep(1.0, True), at, 0.030, -0.15 + 0.3 * (j % 2)); fx.add(creak(0.2, 0.7, 330, 11 + j), at + 0.05, 0.006, 0.1)
fx.add(whoosh(0.62, 0.8), 2.36, 0.022, 0.35); fx.add(whoosh(0.66, 0.8), 3.22, 0.020, -0.2); fx.add(swish(0.8, 0.5, 14), 3.55, 0.012, 0.0); fx.add(thud(0.9, 15, 100), 4.22, 0.050, 0.0); fx.add(creak(0.3, 0.7, 210, 16), 4.28, 0.008, 0.1)
# ---- 2. gone: a room finds out ----
fx.add(shaped(crowd(1.6, 1.0, 20, 1.05), [(0, 0), (0.10, 1), (0.5, 0.75), (1.6, 0)]), 4.98, 0.020, 0.0)
for j, at in enumerate(walk_steps(4.7, 1.9, STR(0.95), 4.98, 6.35)): fx.add(boot(1.0, 21 + j), at, 0.030, 0.55 - 0.08 * j)
fx.add(jingle(0.8, 28), 5.3, 0.006, 0.4)
# ---- 3. steal: a stone stairwell: the frame against the wall, the panel sliding free, a breath of cloth ----
fx.add(shaped(filt(np.random.default_rng(30).standard_normal(int(0.95 * SR)), 300, 2600) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt(int(0.95 * SR)))), [(0, 0), (0.15, 1), (0.7, 0.8), (0.95, 0)]), 6.42, 0.0085, 0.25); fx.add(thud(0.9, 31, 150), 6.40, 0.030, 0.25); fx.add(thud(0.8, 32, 230), 7.36, 0.026, 0.3); fx.add(swish(0.7, 0.4, 33), 7.75, 0.009, 0.2)
# ---- 4. out: Paris on an August morning ----
for j, at in enumerate(walk_steps(8.2, 1.15, STR(0.8), 8.35, 10.3)): fx.add(boot(1.0, 40 + j), at, 0.034 * max(0.2, 1 - 0.38 * max(0, at - 9.1)), 0.05)
trotters(8.42, 10.95, 2.9, 0.016, 0.008, -0.45, 50); trotters(8.55, 10.95, 2.7, 0.006, 0.015, -0.2, 160); fx.add(shaped(rattle(2.7, 1.0, 17, 60), [(0, 0.5), (0.3, 1), (1.6, 0.7), (2.7, 0)]), 8.38, 0.016, -0.35); fx.add(shaped(putter(2.6, 17, 1.0, 61), [(0, 0), (0.3, 1), (2.6, 0.2)]), 8.45, 0.011, 0.1)
fx.add(shaped(murmur(2.6, 1.0, 62, 9), [(0, 0), (0.3, 1), (2.6, 0)]), 8.4, 0.007, 0.3); fx.add(sparrow(1.0, 63), 9.3, 0.007, 0.6); fx.add(sparrow(1.0, 64), 10.25, 0.007, -0.6); fx.add(bigben(392, 2.6, 1.0), 9.62, 0.012, -0.5); fx.add(whoosh(1.2, 0.7), 9.25, 0.009, 0.0)
# ---- 5. narrator, beside the empty place: a photographer at work ----
fx.add(fade(murmur(1.9, 1.0, 70, 8), 0.3, 0.3), 10.9, 0.007, 0.2); fx.add(shutter(0.8), 11.60, 0.014, 0.55); fx.add(flashpowder(1.0, 71), 11.62, 0.040, 0.5); fx.add(footstep(0.8, True), 12.3, 0.014, -0.5)
# ---- 6. thief: the locked door on the stairs; a plumber's key; daylight ----
fx.add(ratchet(0.9, 3, 0.05, 1900, 80), 13.02, 0.020, -0.2); fx.add(thud(0.7, 81, 170), 13.30, 0.030, -0.2); fx.add(creak(0.95, 1.0, 175, 82), 13.38, 0.024, -0.25); fx.add(shaped(murmur(1.3, 1.0, 83, 6), [(0, 0), (0.5, 1), (1.3, 0.2)]), 13.9, 0.005, -0.4); fx.add(sparrow(1.0, 84), 14.25, 0.009, -0.4); fx.add(sparrow(0.9, 85), 14.95, 0.006, -0.3); fx.add(thud(0.6, 86, 120), 14.38, 0.018, -0.3); fx.add(swish(0.6, 0.35, 87), 14.2, 0.007, 0.0)
# ---- 7. mug: the file card ----
fx.add(paper(1.0, 0.45), 15.46, 0.024, 0.0); fx.add(rustle(0.4, 0.6, 60), 15.62, 0.006, 0.1); fx.add(seal_press(1.0), 16.42, 0.050, 0.0); fx.add(thud(0.8, 90, 95), 16.42, 0.035)
# ---- 8. work: the shop: a light hammer, glass going into its frame ----
for j, at in enumerate([17.52, 17.80, 18.10]): fx.add(hammer_nail(0.7, 91 + j), at, 0.012, 0.65)
fx.add(shaped(ping(2650, 0.8, 1.0, 0.1), [(0, 0.5), (0.8, 0)]), 18.70, 0.0045, 0.0); fx.add(thud(0.7, 95, 260), 18.72, 0.024, 0.0); fx.add(clink(0.7, 96), 18.74, 0.008, 0.05); fx.add(swish(0.5, 0.5, 97), 17.95, 0.005, 0.0)
# ---- 9. plan: a sheet, a pen line, two pins ----
fx.add(paper(0.9, 0.4), 19.08, 0.018, 0.0); fx.add(fade(pen(0.75, 1.0, 100), 0.05, 0.08), 19.58, 0.009, 0.0)
# ---- 10. hidden: a nib, a clock, a stove, a chair ----
fx.add(fade(pen(1.75, 1.0, 110), 0.05, 0.1), 20.72, 0.011, 0.15); fx.add(creak(0.3, 0.8, 240, 111), 21.5, 0.008, 0.2)
for j in range(5): fx.add(clock_tick(1.0, j % 2 == 0), 20.75 + 0.45 * j, 0.010, 0.55)
fx.add(shaped(whoosh(1.0, 0.8), [(0, 1), (1, 1)]), 21.6, 0.008, 0.0)
# ---- 11. years: seasons at the window, the trunk ----
fx.add(shaped(wind(2.3, 1.0, 120, 640), [(0, 0), (0.4, 1), (0.9, 0.25), (1.4, 0.9), (2.3, 0)]), 22.65, 0.012, -0.2); fx.add(ratchet(0.9, 2, 0.06, 1500, 121), 23.18, 0.018, -0.1); fx.add(creak(0.85, 1.0, 150, 122), 23.28, 0.020, -0.1); fx.add(thud(0.8, 123, 120), 24.14, 0.030, -0.25); fx.add(rustle(0.4, 0.5, 60), 23.9, 0.005, 0.0)
# ---- 12. map: the night express ----
fx.add(steam_whistle(0.75, 1.0), 25.02, 0.014, -0.25)
for j in range(15): at = 24.94 + 0.147 * j; fx.add(chuff(1.0, 130 + j), at, (0.026 if j % 4 == 0 else 0.015) * (1 if at < 26.8 else 0.6), -0.3 + 0.04 * j)
fx.add(shaped(rattle(2.3, 1.0, 22, 131), [(0, 0), (0.4, 1), (1.8, 0.9), (2.3, 0)]), 24.9, 0.010, 0.0)
# ---- 13. hotel: latches, the false bottom, a Florentine bell ----
fx.add(ratchet(0.8, 2, 0.05, 1700, 140), 27.22, 0.014, -0.25); fx.add(creak(0.36, 1.0, 200, 141), 27.24, 0.020, -0.25); fx.add(thud(0.8, 142, 190), 27.57, 0.026, -0.3); fx.add(swish(0.7, 0.6, 143), 27.8, 0.009, -0.1); fx.add(bigben(330, 3.0, 1.0), 28.42, 0.012, 0.55); fx.add(bigben(247, 2.6, 1.0), 29.0, 0.008, 0.6); fx.add(footstep(0.8, True), 28.62, 0.014, 0.4)
# ---- 14. recognised: glass over varnish, one sharp breath ----
fx.add(swish(0.5, 0.7, 150), 29.45, 0.005, 0.1); fx.add(clink(0.5, 151), 29.72, 0.004, 0.1); m_ = int(0.34 * SR); fx.add(filt(np.random.default_rng(152).standard_normal(m_), 900, 3600) * np.sin(np.pi * tt(m_) / 0.34) ** 1.5 * 0.4, 30.55, 0.020, 0.0)
# ---- 15. the call: the crank, the bell, boots passing the window ----
for j in range(4): fx.add(ratchet(0.6, 3, 0.03, 1200, 160 + j), 31.58 + 0.11 * j, 0.011, -0.35)
fx.add(phonebell(0.42, 1.0), 31.66, 0.014, -0.35); fx.add(ratchet(0.8, 1, 0.03, 1500, 165), 32.12, 0.013, -0.3); fx.add(shaped(murmur(1.2, 1.0, 166, 3), [(0, 0), (0.1, 1), (1.2, 0)]), 32.15, 0.004, -0.35)
for j, at in enumerate(walk_steps(31.6, 1.05, STR(0.8), 31.75, 33.7)): fx.add(boot(1.0, 170 + j), at, 0.017, 0.5 - 0.06 * j); fx.add(boot(1.0, 180 + j), at + 0.21, 0.012, 0.6 - 0.06 * j)
# ---- 16. arrest: rain, three pairs of boots, steel ----
for w, (o, g, p) in enumerate([(0.0, 1.0, 0.0), (0.03, 0.8, -0.4), (0.05, 0.8, 0.4)]):
    for j, at in enumerate(walk_steps(33.4, 0.95, STR(0.62), 33.6, 35.5)): fx.add(boot(1.0, 190 + j + 9 * w), at + o, 0.026 * g, p); fx.add(splash(0.6, 220 + j + 9 * w), at + o + 0.01, 0.006 * g, p)
fx.add(ratchet(1.0, 6, 0.032, 2500, 195), 34.18, 0.030, 0.05); fx.add(jingle(0.8, 196), 34.42, 0.010, 0.05); fx.add(shaped(murmur(1.9, 1.0, 197, 9), [(0, 0), (0.3, 1), (1.4, 0.9), (1.9, 0)]), 33.55, 0.009, -0.4)
# ---- 17. recovered: applause under stone, two trays of flash powder ----
fx.add(shaped(applause(2.5, 1.0, 20, 4.4, 200), [(0, 0), (0.4, 0.8), (1.3, 1), (1.9, 0.9), (2.5, 0)]), 35.2, 0.022, 0.1); fx.add(shaped(crowd(2.2, 1.0, 201, 1.1), [(0, 0), (1.2, 0.6), (1.45, 1), (2.2, 0)]), 35.3, 0.010, -0.2)
for j, at in enumerate(walk_steps(35.0, 0.95, STR(0.5), 35.4, 36.62)): fx.add(footstep(1.0, False), at, 0.014, -0.15 + 0.3 * (j % 2))
fx.add(shutter(1.0), 36.59, 0.022, -0.35); fx.add(flashpowder(1.0, 202), 36.62, 0.050, -0.35); fx.add(flashpowder(0.9, 203), 36.67, 0.040, 0.4)
# ---- 18. narrator at the kiosk: a street with news in it ----
trotters(37.8, 40.0, 2.8, 0.007, 0.010, -0.5, 300); fx.add(shaped(rattle(2.5, 1.0, 14, 210), [(0, 0), (0.4, 1), (2.0, 0.8), (2.5, 0)]), 37.65, 0.009, -0.4); fx.add(rustle(0.5, 0.8, 90), 37.95, 0.009, 0.1); fx.add(paper(0.6, 0.3), 39.1, 0.009, 0.1); fx.add(sparrow(1.0, 211), 38.75, 0.006, 0.6); fx.add(shaped(murmur(2.4, 1.0, 212, 7), [(0, 0), (0.3, 1), (2.0, 1), (2.4, 0)]), 37.7, 0.006, 0.4)
# ---- 19-20. the queue, then her return ----
fx.add(shaped(murmur(3.0, 1.0, 220, 14), [(0, 0), (0.4, 1), (2.4, 1), (3.0, 0)]), 40.0, 0.011, -0.1)
for j in range(7): fx.add(footstep(1.0, True), 40.3 + 0.36 * j + 0.12 * hsh(j, 1), 0.011, -0.6 + 1.2 * hsh(j, 2))
fx.add(shaped(crowd(1.8, 1.0, 230, 1.15), [(0, 0), (0.35, 1), (1.1, 0.7), (1.8, 0)]), 42.8, 0.015, 0.0); fx.add(shutter(0.9), 43.53, 0.016, -0.55); fx.add(flashpowder(0.9, 231), 43.55, 0.036, -0.5)
# ---- 21. today: a soft hall full of telephones ----
fx.add(shaped(murmur(4.0, 1.0, 240, 16), [(0, 0), (0.5, 1), (1.6, 0.9), (2.8, 0.35), (4.0, 0)]), 44.2, 0.011, 0.0)
for i in range(9):
    at = 44.5 + i * 0.41 + 0.2 * hsh(i, 9)
    if at < 47.4: fx.add(shutter(0.8), at, 0.011 if at < 46 else 0.006, (hsh(i, 11) - 0.5) * 1.6)
# ---- overlay events ----
EV = json.load(open('events.json'))
for e in EV:
    k, at = e['kind'], e['t']
    if k == 'tick':
        if e.get('soft'): fx.add(clock_tick(0.9, True), at, 0.012)
        else: fx.add(click(1.0, 0.02, 1100, 6000), at, 0.014); fx.add(bell(1568, 0.9, 1.0), at, 0.006)
    elif k == 'print': fx.add(paper(0.9, 0.25), at - 0.12, 0.018, 0.1); fx.add(thud(0.6, int(at * 10), 150), at, 0.018, 0.1)
    elif k == 'pin': fx.add(click(1.0, 0.03, 700, 4200), at, 0.022, -0.2 + 0.1 * (int(at * 10) % 5)); fx.add(thud(0.7, int(at * 100), 210), at, 0.020)
    elif k in ('hdr', 'title', 'end'): fx.add(whoosh(0.5, 0.5), at - 0.1, 0.0035)
    elif k == 'chip': fx.add(click(0.7, 0.02, 1200, 5000), at + 0.05, 0.0040, -0.2)
fx.y = reverb(fx.y, 1.5, 0.15, seed=7)
FXENV = [(0, 1.122), (4.2, 1.122), (4.6, 1.000), (6.2, 1.000), (6.6, 1.778), (8.1, 1.778), (8.5, 1.122), (10.8, 1.122), (11.3, 1.000), (12.6, 1.122), (13.3, 1.778), (15.2, 1.778), (15.6, 1.000), (16.9, 1.000), (17.4, 1.778), (18.9, 1.778), (19.3, 1.413), (20.4, 1.413), (20.8, 1.413), (24.4, 1.413), (24.8, 1.000), (26.9, 1.000), (27.3, 1.259), (29.3, 1.259), (29.6, 1.778), (31.3, 1.778), (31.6, 1.122), (33.5, 1.122), (33.8, 1.000), (35.0, 1.000), (35.5, 1.778), (36.35, 1.585), (36.6, 1.000), (37.4, 1.122), (37.9, 1.778), (40.0, 1.778), (40.4, 1.585), (42.8, 1.585), (43.4, 1.122), (44.0, 1.259), (44.6, 1.585), (47.5, 1.413), (49, 1.413)]   # evens the effects out from scene to scene
fx.y *= env_pts(FXENV)
