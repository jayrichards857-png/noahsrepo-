# ---- hook (0-4.9): dawn, an empty gallery. A clock, one low string, three notes of the smile; the air tightens as she comes off the wall ----
put(strings(['C2', 'G2'], 4.35, 0.24, 0.02, 0.10, 700), 0.0); put(pizz(hz('C2'), 0.42, 0.9), 0.02); put(celesta(hz('G5'), 1.8, 0.16), 0.02, 1.0, 0.2); put(celesta(hz('Ab5'), 1.2, 0.13), 0.44, 1.0, 0.2); put(celesta(hz('G5'), 1.6, 0.14), 0.62, 1.0, 0.2)
for j in range(10): at = 0.42 * j; put(pizz(hz('C3' if j % 2 == 0 else 'G2'), 0.15 + 0.012 * j, 0.35), at + 0.42, 1.0, -0.2); put(woodblock(0.045, 1150 if j % 2 else 920), at + 0.42, 1.0, 0.35)
put(tremolo(['Eb4', 'G4'], 2.9, 0.12, 11, 2000, 1.2, 0.08), 1.35, 1.0, 0.25); put(tremolo(['F#4', 'C5'], 1.6, 0.10, 12, 2400, 1.0, 0.05), 2.65, 1.0, -0.25); line([('C3', 1.36, 0.75), ('Eb3', 2.12, 0.6), ('F#3', 2.75, 1.42)], lambda f, d: cello(f, d, 0.22), 1.0, -0.15)
put(riser(1.2, 0.11, 400, 5000), 3.02); put(boom(1.9, 0.42, 60, 30), 4.24)                                  # "suddenly": everything stops on the empty wall
put(celesta(hz('F#5'), 1.6, 0.15), 4.62, 1.0, 0.15)
# ---- gone (4.95-6.3): the alarm: a shiver in the strings, a bassoon that does not know where to look ----
put(brass(['C3', 'F#3', 'A3'], 0.55, 0.20, 0.02, 0.35, 2200), 4.97, 1.0, 0.05); put(tremolo(['C4', 'Eb4', 'F#4', 'A4'], 1.35, 0.17, 12, 2600, 0.03, 0.30), 4.97, 1.0, 0.1); put(timp(hz('C2'), 0.30, 1.4), 4.97)
line([('C3', 5.40, 0.16), ('Eb3', 5.60, 0.16), ('D3', 5.80, 0.16), ('F#2', 6.0, 0.24)], lambda f, d: bassoon(f, d, 0.18), 1.0, 0.2)
# ---- steal / out (6.3-10.95): the sly waltz; accordion and full street band when he walks out into Paris ----
Q = 0.42
Cm = ['C3', 'Eb4', 'G4', 'C5']; G7 = ['G2', 'D4', 'F4', 'B4']; Fm = ['F2', 'C4', 'F4', 'Ab4']; Abm = ['Ab2', 'C4', 'Eb4', 'Ab4']
waltz(6.3, Q, [Cm, G7], 8.8, 0.95, False); tune(SM[:6], 6.3, Q, lambda f, d: clarinet(f, d, 0.23), 1.0, 0.1, 8.82)
put(strings(['C3', 'G3'], 1.3, 0.10, 0.2, 0.3, 1100), 6.3); put(strings(['B2', 'F3'], 1.25, 0.10, 0.2, 0.3, 1100), 7.56)
waltz(8.82, Q, [Fm, G7], 10.95, 1.0, True, True); tune([('Ab4', 1.5), ('Bb4', 0.5), ('C5', 1), ('F5', 1), ('D5', 1)], 8.82, Q, lambda f, d: accordion(f, d, 0.17), 1.0, 0.12, 10.93); tune([('Ab4', 1.5), ('Bb4', 0.5), ('C5', 1), ('F5', 1), ('D5', 1)], 8.82, Q, lambda f, d: violins(f, d, 0.11), 1.0, -0.2, 10.93)
# ---- narrator (10.95-12.7): the band stops to listen ----
put(pizz(hz('G2'), 0.36, 0.9), 10.97); put(strings(['G3', 'B3', 'F4'], 1.8, 0.10, 0.25, 0.4, 1500), 10.95); line([('B4', 11.36, 0.2), ('C5', 11.58, 0.2), ('D5', 11.80, 0.5)], lambda f, d: clarinet(f, d, 0.13), 1.0, 0.25); put(celesta(hz('Ab5'), 1.3, 0.12), 12.1, 1.0, 0.25); put(celesta(hz('G5'), 1.3, 0.11), 12.38, 1.0, 0.25)
# ---- thief (12.7-15.5): the theme goes underground: low cello, footfall pizzicato; light and a horn as the door opens ----
for j in range(7): put(pizz(hz(['C2', 'G2', 'C2', 'G2', 'Ab1', 'Eb2', 'G1'][j]), 0.30, 0.7), 12.74 + 0.4 * j, 1.0, -0.1); put(pizz(hz(['Eb3', 'Eb3', 'F#3', 'F#3', 'Eb3', 'Ab3', 'B2'][j]), 0.13, 0.35), 12.94 + 0.4 * j, 1.0, 0.25)
line([('G2', 12.74, 0.58), ('Ab2', 13.34, 0.18), ('G2', 13.54, 0.38), ('Eb3', 13.94, 0.78), ('D3', 14.74, 0.38), ('B2', 15.14, 0.34)], lambda f, d: cello(f, d, 0.27), 1.0, -0.1); put(tremolo(['G4', 'C5'], 1.2, 0.08, 10, 2200, 0.9, 0.25), 13.4, 1.0, 0.25); put(horn(hz('Eb4'), 0.9, 0.10), 14.1, 1.0, 0.2); put(strings(['Ab3', 'C4', 'Eb4'], 1.4, 0.11, 0.35, 0.3, 1900), 14.1)
# ---- mug (15.5-17.4): his name, on two chords ----
put(brass(['C2', 'G2', 'C3', 'Eb3'], 0.72, 0.27, 0.03, 0.35, 1900), 15.80); put(timp(hz('C2'), 0.36, 1.5), 15.80); put(strings(['C3', 'G3', 'Eb4'], 0.7, 0.14, 0.03, 0.25, 2200), 15.80); put(brass(['Ab1', 'Eb2', 'Ab2', 'C3', 'F#3'], 0.95, 0.27, 0.03, 0.45, 2100), 16.42); put(timp(hz('Ab1'), 0.36, 1.6), 16.42); put(strings(['C4', 'F#4'], 1.0, 0.13, 0.03, 0.4, 2400), 16.42, 1.0, 0.15); put(celesta(hz('G5'), 1.2, 0.11), 17.05, 1.0, 0.2)
# ---- work (17.4-19.15): a sunny workshop, years before: the waltz in E flat, harp and clarinet ----
P = 0.40
for b, ch in enumerate([['Eb3', 'Bb3', 'G4'], ['Bb2', 'F3', 'D4', 'Ab4']]):
    for k, nm in enumerate((ch * 3)[:6]): at = 17.44 + b * 3 * P * 0.75 + k * P * 0.375; put(harp(hz(nm), 1.3, 0.16), at, 1.0, -0.25 + 0.08 * k)
put(strings(['Eb3', 'G3', 'Bb3'], 0.95, 0.10, 0.15, 0.2, 1700), 17.42); put(strings(['D3', 'F3', 'Bb3'], 0.95, 0.10, 0.15, 0.2, 1700), 18.32); line([('Bb4', 17.46, 0.4), ('C5', 17.9, 0.14), ('Bb4', 18.06, 0.26), ('G5', 18.36, 0.5), ('F5', 18.88, 0.26)], lambda f, d: clarinet(f, d, 0.19), 1.0, 0.15)
# ---- plan (19.15-20.7): he works it out: a ticking figure that climbs a step at a time ----
for j in range(12): at = 19.18 + 0.126 * j; put(pizz(hz(['C3', 'G3', 'Eb4', 'G3', 'D3', 'Ab3', 'F4', 'Ab3', 'Eb3', 'B3', 'G4', 'B3'][j]), 0.20 + 0.01 * j, 0.3), at, 1.0, -0.2 + 0.4 * (j % 2)); put(woodblock(0.04 if j % 2 else 0.065, 1050), at, 1.0, 0.3)
put(strings(['C2'], 1.5, 0.18, 0.05, 0.12, 800), 19.18); put(tremolo(['C4', 'G4'], 1.5, 0.07, 12, 2200, 1.2, 0.08), 19.18, 1.0, 0.2)
# ---- hidden (20.7-22.7): the detective writes; a pompous bassoon; under the table, she smiles ----
for j, (b, c) in enumerate([('C2', 'Eb3'), ('G2', 'D3'), ('C2', 'Eb3')]): put(pizz(hz(b), 0.34, 0.7), 20.74 + 0.44 * j); put(pizz(hz(c), 0.14, 0.3), 20.96 + 0.44 * j, 1.0, 0.2)
line([('G3', 20.74, 0.28), ('Ab3', 21.07, 0.08), ('G3', 21.18, 0.16), ('Eb4', 21.40, 0.36), ('D4', 21.84, 0.14)], lambda f, d: bassoon(f, d, 0.20), 1.0, -0.15); put(strings(['Ab2', 'C3', 'F#3'], 0.95, 0.14, 0.3, 0.3, 1300), 21.95); put(tremolo(['C4', 'F#4'], 0.95, 0.08, 10, 2200, 0.35, 0.25), 21.95, 1.0, 0.25)
for nm, at in [('G5', 22.16), ('Ab5', 22.40), ('G5', 22.54)]: put(celesta(hz(nm), 1.4, 0.15), at, 1.0, 0.15)
# ---- years (22.7-24.85): two years in twelve quickening bars of clockwork ----
at = 22.74; j = 0; g = 0.150
AR = ['C5', 'Eb5', 'G5', 'C6', 'Ab4', 'C5', 'Eb5', 'Ab5', 'F4', 'Ab4', 'D5', 'F5', 'G4', 'B4', 'D5', 'G5', 'C5', 'Eb5', 'G5', 'C6']
while at < 24.42 and j < 40: put(celesta(hz(AR[j % 20]), 0.8, 0.095), at, 1.0, -0.3 + 0.6 * (j % 4) / 3); put(harp(hz(AR[j % 20]) / 2, 0.7, 0.10), at, 1.0, 0.3 - 0.6 * (j % 4) / 3); put(woodblock(0.05 if j % 2 else 0.075, 1000 if j % 2 else 1250), at, 1.0, 0.1); at += g; g = max(0.066, g * 0.945); j += 1
for nm, a0, d in [('C3', 22.74, 0.62), ('Ab2', 23.34, 0.5), ('F2', 23.82, 0.36), ('G2', 24.16, 0.36)]: put(strings([nm, hz(nm) * 2], d + 0.15, 0.17, 0.05, 0.15, 1100), a0)
put(strings(['C3', 'G3', 'Eb4', 'C5'], 0.62, 0.20, 0.03, 0.35, 2300), 24.50); put(timp(hz('C2'), 0.24, 1.2), 24.50); put(triangle(0.05), 24.50, 1.0, 0.2)
# ---- map (24.85-27.2): the train: strings and brushes for wheels, the theme on clarinet, and Italy on the horizon ----
E = 0.147
for j in range(16):
    at = 24.90 + E * j; ch = [['C3', 'G3'], ['Ab2', 'Eb3'], ['F2', 'C3'], ['G2', 'D3']][j // 4]; put(strings([ch[0], ch[1]], E * 1.15, 0.22 if j % 4 == 0 else 0.13, 0.012, 0.05, 1500), at, 1.0, -0.1); put(snare(0.075 if j % 4 == 2 else 0.032), at, 1.0, 0.2); 
    if j % 4 == 0: put(bdrum(0.20), at)
line([('G4', 24.92, 0.40), ('Ab4', 25.36, 0.12), ('G4', 25.50, 0.27), ('Eb5', 25.79, 0.55), ('D5', 26.37, 0.27), ('C5', 26.67, 0.27), ('D5', 26.96, 0.22)], lambda f, d: clarinet(f, d, 0.19), 1.0, 0.12); line([('G3', 24.92, 0.55), ('Ab3', 25.50, 0.55), ('C4', 26.08, 0.55), ('B3', 26.67, 0.5)], lambda f, d: cello(f, d, 0.15), 1.0, -0.2)
# ---- hotel (27.2-29.35): Florence: a mandolin sings the theme; the bass is still uneasy ----
MA = [('G4', 27.24, 0.52), ('Ab4', 27.78, 0.16), ('G4', 27.96, 0.32), ('C5', 28.32, 0.34), ('Eb5', 28.68, 0.42), ('D5', 29.12, 0.22)]
line(MA, lambda f, d: mandolin(f, d, 0.21), 1.0, 0.15); line([(n[:-1] + str(int(n[-1]) - 1), a, d) for n, a, d in MA], lambda f, d: mandolin(f, d, 0.09, 12.2), 1.0, -0.25)
for j, (b, c) in enumerate([('C3', ['Eb4', 'G4']), ('G2', ['D4', 'F4']), ('Ab2', ['C4', 'Eb4']), ('F2', ['C4', 'Ab4'])]):
    at = 27.24 + 0.54 * j; put(pizz(hz(b), 0.30, 0.8), at, 1.0, -0.1); [put(harp(hz(k), 0.8, 0.10), at + 0.27 + 0.008 * i, 1.0, -0.3) for i, k in enumerate(c)]
put(strings(['C3', 'G3'], 1.1, 0.09, 0.2, 0.2, 1200), 27.24); put(strings(['Ab2', 'Eb3'], 1.1, 0.09, 0.2, 0.2, 1200), 28.30)
# ---- recognised (29.35-31.6): breath held over the glass, then he knows ----
put(strings(['G2', 'D3'], 1.2, 0.13, 0.25, 0.1, 900), 29.35); put(strings(['B5'], 1.15, 0.07, 0.4, 0.05, 5000, 0.002), 29.38, 1.0, 0.25)
for nm, at in [('G5', 29.46), ('Ab5', 29.86), ('G5', 30.04)]: put(celesta(hz(nm), 1.3, 0.14), at, 1.0, 0.15)
put(brass(['C3', 'F#3', 'C4'], 0.42, 0.20, 0.015, 0.25, 2600), 30.52); put(timp(hz('F#2'), 0.32, 1.2), 30.52); put(tremolo(['F#4', 'C5', 'Eb5'], 1.1, 0.13, 13, 3000, 0.02, 0.12), 30.52, 1.0, 0.1); line([('C3', 30.86, 0.14), ('D3', 31.04, 0.14), ('Eb3', 31.22, 0.14), ('F#3', 31.40, 0.18)], lambda f, d: bassoon(f, d, 0.15), 1.0, -0.2)
# ---- the call (31.6-33.6): the trap closes: an ostinato that will not stop climbing ----
E = 0.1225
for j in range(16):
    at = 31.62 + E * j; r_ = ['C3', 'C3', 'D3', 'Eb3'][j // 4]; put(strings([hz(r_) / 2, hz(r_)], E * 1.1, (0.22 if j % 4 == 0 else 0.14) + 0.004 * j, 0.01, 0.04, 1500 + 60 * j), at, 1.0, -0.1); put(pizz(hz(['G4', 'Ab4', 'G4', 'F#4'][j % 4]) * [1, 1, 1.1225, 1.1892][j // 4], 0.11 + 0.005 * j, 0.25), at, 1.0, 0.3); put(snare(0.02 + 0.004 * j), at, 1.0, 0.2)
    if j % 4 == 0: put(timp(hz(r_) / 2, 0.20 + 0.02 * (j // 4), 0.7), at)
put(tremolo(['G4', 'C5'], 1.0, 0.09, 13, 2600, 0.7, 0.05), 31.62, 1.0, 0.2); put(tremolo(['Ab4', 'D5'], 0.5, 0.12, 13, 3000, 0.1, 0.05), 32.60, 1.0, 0.2); put(tremolo(['B4', 'F5'], 0.55, 0.14, 14, 3400, 0.1, 0.04), 33.09, 1.0, 0.2); put(riser(0.9, 0.09, 500, 6000), 32.72)
# ---- the arrest (33.6-35.3): one great chord, his theme walked off in the low brass ----
put(brass(['C2', 'G2', 'C3', 'Eb3'], 0.68, 0.29, 0.02, 0.3, 2100), 33.62); put(timp(hz('C2'), 0.42, 1.5), 33.62); put(brass(['Ab1', 'Ab2', 'C3', 'Eb3', 'G3'], 1.05, 0.33, 0.02, 0.5, 2400), 34.32); put(timp(hz('Ab1'), 0.50, 1.8), 34.32); put(boom(2.0, 0.26, 56, 30), 34.32); put(cymbal(0.075, 1.8), 34.32); put(strings(['Ab3', 'C4', 'Eb4', 'G4'], 1.05, 0.18, 0.02, 0.5, 2700), 34.32)
line([('G3', 33.64, 0.42), ('Ab3', 34.08, 0.2), ('G3', 34.34, 0.4), ('D3', 34.78, 0.4)], lambda f, d: cello(f, d, 0.24), 1.0, -0.15)
# ---- recovered (35.3-37.65): the clouds part: the same notes, one of them raised a half step ----
put(strings(['G2', 'D3', 'G3', 'B3', 'D4'], 1.42, 0.17, 0.35, 0.25, 1900), 35.22); line([('G4', 35.36, 0.52), ('A4', 35.90, 0.16), ('G4', 36.08, 0.46)], lambda f, d: horn(f, d + 0.12, 0.17), 1.0, -0.1); put(swell_cym(0.9, 0.05), 35.74, 1.0, 0.1)
for j, nm in enumerate(['C4', 'E4', 'G4', 'C5', 'E5', 'G5', 'C6']): put(harp(hz(nm), 1.8, 0.14), 36.36 + 0.042 * j, 1.0, -0.4 + 0.13 * j)
put(strings(['C3', 'G3', 'E4', 'C5'], 1.25, 0.24, 0.05, 0.5, 2700), 36.62); put(violins(hz('E5'), 0.72, 0.17), 36.62, 1.0, 0.2); put(violins(hz('D5'), 0.3, 0.14), 37.36, 1.0, 0.2); put(timp(hz('C2'), 0.26, 1.6), 36.62); put(triangle(0.05), 36.62, 1.0, 0.3)
# ---- narrator (37.65-40.1): the waltz again, in the major and in good humour ----
Q2 = 0.408
CM = ['C3', 'E4', 'G4', 'C5']; GD = ['G2', 'D4', 'F4', 'B4']; FM = ['F2', 'C4', 'F4', 'A4']; AM = ['A2', 'C4', 'E4', 'A4']
waltz(37.66, Q2, [CM, GD], 40.12, 0.72, True); tune([('G4', 1.5), ('A4', 0.5), ('G4', 1), ('B4', 1), ('C5', 1), ('D5', 1)], 37.66, Q2, lambda f, d: clarinet(f, d, 0.15), 1.0, 0.2, 40.1)
# ---- fame (40.1-42.9): everyone wants to see: strings take the tune, the band grows ----
waltz(40.11, Q2, [CM, AM, FM], 42.95, 1.0, True, True); tune(UP(SJ[:3], 0) + [('E5', 2), ('D5', 1), ('C5', 1), ('D5', 1)], 40.11, Q2, lambda f, d: violins(f, d, 0.20), 1.0, 0.1, 42.93); tune([('E4', 2), ('G4', 1), ('A4', 2), ('G4', 1), ('F4', 1), ('A4', 1)], 40.11, Q2, lambda f, d: cello(f, d, 0.13), 1.0, -0.25, 42.93); put(strings(['C3', 'G3', 'E4'], 1.25, 0.10, 0.1, 0.2, 1900), 40.11); put(strings(['A2', 'E3', 'C4'], 1.25, 0.11, 0.1, 0.2, 1900), 41.33); put(strings(['F2', 'C3', 'A3'], 0.85, 0.13, 0.1, 0.1, 2000), 42.56)
# ---- back on her wall (42.9-44.3), then the whole world (44.3): full strings, horns, harp ----
put(strings(['G2', 'D3', 'B3', 'F4'], 1.55, 0.18, 0.08, 0.15, 2200), 43.0); line([('B4', 43.0, 0.38), ('C5', 43.42, 0.38), ('D5', 43.84, 0.36), ('E5', 44.24, 0.62)], lambda f, d: violins(f, d, 0.21), 1.0, 0.1); line([('G3', 43.0, 0.75), ('B3', 43.84, 0.9)], lambda f, d: horn(f, d + 0.1, 0.13), 1.0, -0.2)
for j in range(8): put(pizz(hz(['G2', 'D3', 'G3', 'B3'][j % 4]), 0.16, 0.4), 43.0 + 0.205 * j, 1.0, -0.2)
put(swell_cym(1.3, 0.075), 43.62, 1.0, 0.1); [put(harp(hz(nm), 1.9, 0.12), 44.64 + 0.045 * j, 1.0, -0.4 + 0.13 * j) for j, nm in enumerate(['G3', 'C4', 'E4', 'G4', 'C5', 'E5', 'G5'])]
put(strings(['F2', 'C3', 'A3', 'F4'], 0.42, 0.15, 0.1, 0.1, 2400), 44.55); put(strings(['C2', 'C3', 'G3', 'E4', 'G4', 'C5'], 2.1, 0.30, 0.05, 0.9, 3000), 44.95); put(timp(hz('C2'), 0.32, 1.9), 44.95); put(cymbal(0.06, 2.4), 44.95); put(horn(hz('G4'), 1.3, 0.16), 44.95, 1.0, -0.2); put(violins(hz('G5'), 1.02, 0.22), 44.95, 1.0, 0.15)
line([('A5', 46.02, 0.34), ('G5', 46.38, 0.34), ('E5', 46.74, 0.52)], lambda f, d: violins(f, d, 0.17), 1.0, 0.15); put(strings(['F2', 'C3', 'A3', 'C4'], 0.95, 0.17, 0.1, 0.35, 2000), 46.02); put(strings(['G2', 'D3', 'B3', 'F4'], 0.65, 0.13, 0.15, 0.25, 1900), 46.78)
# ---- settle (47.2-49): the smile, on celesta, finally home ----
for nm, at in [('G5', 46.92), ('A5', 47.13), ('G5', 47.28), ('C6', 47.56)]: put(celesta(hz(nm), 1.9, 0.15), at, 1.0, 0.15)
put(strings(['C3', 'G3', 'E4', 'C5'], 1.55, 0.20, 0.12, 1.0, 1700), 47.32); put(harp(hz('C3'), 1.6, 0.20), 47.36, 1.0, -0.2); put(harp(hz('G3'), 1.5, 0.15), 47.46, 1.0, 0.0); put(harp(hz('E4'), 1.4, 0.15), 47.56, 1.0, 0.2); put(pizz(hz('C2'), 0.26, 1.0), 47.36)
music = reverb(music, 1.9, 0.20, seed=3)
MENV = [(0, 1.189), (1.5, 1.122), (4.1, 1.000), (4.9, 1.000), (8.6, 1.000), (9.1, 1.413), (10.6, 1.413), (11.0, 1.122), (12.6, 1.000), (15.6, 1.000), (15.9, 1.259), (17.2, 1.259), (17.5, 1.000), (20.9, 1.000), (21.6, 1.189), (27.0, 1.000), (27.4, 1.259), (30.3, 1.334), (30.6, 1.122), (31.4, 1.334), (32.9, 1.122), (33.6, 0.891), (35.0, 0.891), (35.5, 1.679), (36.3, 1.496), (36.7, 1.189), (37.5, 1.122), (41.8, 1.122), (42.3, 1.259), (43.0, 1.259), (43.6, 1.585), (44.8, 1.413), (45.2, 1.334), (45.9, 1.884), (46.8, 1.995), (47.3, 1.334), (49, 1.259)]   # slow hand on the fader: lifts thin passages, holds the big chords back, opens up after the last word
music *= env_pts(MENV)
