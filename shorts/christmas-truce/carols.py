# The two carols, as timed notes shared by the scene (singers' mouths) and the soundtrack (the sung voices).
# Both melodies are public domain: "Stille Nacht" (Franz Gruber, 1818) and "Adeste Fideles" / "O Come, All Ye Faithful" (18th century).
import json
def midi(n):
    names = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    return 12 * (int(n[-1]) + 1) + names[n[0]] + (1 if '#' in n else 0)
# German: Stille Nacht in C, an octave down for men's voices. 6/8, an eighth = 0.27 s. [syllable, vowel, openness, [(note, eighths), ...]]
DE = [('Stil', 'i', 0.55, [('G3', 1.5), ('A3', 0.5)]), ('le', 'e', 0.6, [('G3', 1)]), ('Nacht', 'a', 1.0, [('E3', 3)]),
      ('hei', 'a', 0.9, [('G3', 1.5)]), ('li', 'i', 0.5, [('A3', 0.5)]), ('ge', 'e', 0.6, [('G3', 1)]), ('Nacht', 'a', 1.0, [('E3', 3)]),
      ('Al', 'a', 0.9, [('D4', 2)]), ('les', 'e', 0.6, [('D4', 1)]), ('schläft', 'e', 0.7, [('B3', 3)]),
      ('ein', 'a', 0.85, [('C4', 2)]), ('sam', 'a', 0.9, [('C4', 1)]), ('wacht', 'a', 1.0, [('G3', 3)])]
# British: O Come, All Ye Faithful in C, 4/4, a quarter = 0.5 s, starting on the pickup
EN = [('O', 'o', 0.9, [('C4', 1)]), ('come', 'u', 0.75, [('C4', 1)]), ('all', 'o', 0.95, [('G3', 1)]), ('ye', 'i', 0.55, [('C4', 1)]),
      ('faith', 'e', 0.7, [('D4', 1)]), ('ful', 'u', 0.7, [('G3', 2)]), ('joy', 'o', 0.9, [('E4', 1)]), ('ful', 'u', 0.7, [('D4', 1)]),
      ('and', 'a', 0.9, [('E4', 1)]), ('tri', 'a', 0.85, [('F4', 1)]), ('um', 'u', 0.8, [('E4', 2)]), ('phant', 'a', 1.0, [('D4', 2)])]
def lay(spec, t0, unit):
    out, t = [], t0
    for syl, v, op, notes in spec:
        s0 = t
        for n, d in notes: out.append({'t0': round(t, 3), 't1': round(t + d * unit, 3), 'm': midi(n), 'v': v, 'syl': syl, 'open': op, 'first': t == s0}); t += d * unit
    return out
DE_T0, EN_T0 = 20.95, 26.75
C = {'de': lay(DE, DE_T0, 0.27), 'en': lay(EN, EN_T0, 0.5), 'de_join': round(DE_T0 + 6 * 0.27, 3)}
json.dump(C, open('carols.json', 'w'), indent=0)
print('de', C['de'][0]['t0'], '->', C['de'][-1]['t1'], ' join', C['de_join'], '| en', C['en'][0]['t0'], '->', C['en'][-1]['t1'])
