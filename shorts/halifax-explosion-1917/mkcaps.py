# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {'mont': 'Mont-Blanc,', 'harbor,': 'Harbour,', 'harbor.': 'harbour.'}
DROP = {'blanc,'}
CH = ['One ship collision', 'caused an explosion', 'so powerful', 'that it devastated', 'an entire', 'Canadian city.', 'On December 6th,', '1917,', 'two ships collided', 'in Halifax Harbor,', 'Nova Scotia.', 'One of them,', 'the Mont Blanc,', 'was carrying', 'explosives', 'for World War I.', 'After the collision,', 'a fire broke out', 'aboard the ship.', 'People nearby', 'watched as', 'smoke rose from', 'the burning vessel,', 'unaware of what', 'was about to happen.', 'Then,', 'a massive explosion', 'tore through', 'the harbor.', 'Buildings collapsed,', 'windows shattered', 'across the city,', 'and entire', 'neighborhoods', 'were destroyed.', 'The disaster', 'became known as', 'the Halifax Explosion.', "But here's something", 'remarkable.', 'After hearing about', 'the disaster,', 'Boston sent', 'emergency supplies,', 'doctors,', 'nurses,', 'and other help', 'to Halifax.', 'To this day,', 'Nova Scotia', 'sends Boston', 'a Christmas tree', 'every year', 'as a thank you,', 'A collision', 'that caused', 'unimaginable', 'destruction', 'created a friendship', 'that lasted', 'generations.']
KEY = {1: {'explosion'}, 3: {'devastated'}, 5: {'city.'}, 7: {'1917,'}, 8: {'collided'}, 9: {'halifax'}, 12: {'mont'}, 14: {'explosives'}, 17: {'fire'}, 21: {'smoke'}, 23: {'unaware'}, 26: {'explosion'}, 28: {'harbor.'}, 29: {'collapsed,'}, 30: {'shattered'}, 33: {'neighborhoods'}, 37: {'halifax', 'explosion.'}, 39: {'remarkable.'}, 42: {'boston'}, 43: {'supplies,'}, 44: {'doctors,'}, 45: {'nurses,'}, 49: {'nova', 'scotia'}, 51: {'christmas', 'tree'}, 53: {'thank', 'you,'}, 57: {'destruction'}, 58: {'friendship'}, 60: {'generations.'}}
DUR = 63.4
caps, i = [], 0
for ci, text in enumerate(CH):
    toks = text.split(); ws = W[i:i + len(toks)]; i += len(toks)
    assert [re.sub(r'\W', '', a).lower() for a in toks] == [re.sub(r'\W', '', w['word']).lower() for w in ws], (text, [w['word'] for w in ws])
    words = []
    for w in ws:
        if w['word'].lower() in DROP: words[-1]['e'] = round(w['end'], 2); continue
        s = round(w['start'], 2)
        if words and s < words[-1]['s']: s = words[-1]['s']
        words.append({'w': SPELL.get(w['word'].lower(), w['word']), 's': s, 'e': round(w['end'], 2), 'k': w['word'].lower() in KEY.get(ci, set())})
    caps.append({'words': words, 's': round(max(0, ws[0]['start'] - 0.12), 2), 'end_w': ws[-1]['end']})
assert i == len(W), (i, len(W))
for k, c in enumerate(caps):
    nxt = caps[k + 1]['s'] if k + 1 < len(caps) else 1e9
    c['e'] = round(nxt if nxt - c['end_w'] < 0.6 else c['end_w'] + 0.16, 2); del c['end_w']
json.dump(caps, open('captions.json', 'w'))
print(len(caps), 'caption chunks; last ends', caps[-1]['e'])
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'narration.wav', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(DUR * 30)
rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
a = np.clip(rms / np.percentile(rms[rms > 0], 95), 0, 1); a[a < 0.08] = 0
a = np.convolve(a, [0.25, 0.5, 0.25], 'same')
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
