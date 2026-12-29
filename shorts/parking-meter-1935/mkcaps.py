# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['The first', 'parking meter', 'was invented', 'in 1935,', 'and it eventually', 'changed how cities', 'handled parking', 'forever.', 'Back then,', 'as more Americans', 'bought cars,', 'finding a', 'parking space', 'in busy cities', 'was becoming', 'a growing problem.', 'So, a man named', 'Carl Magee', 'came up with', 'an unusual solution.', 'He helped develop', "the world's first", 'parking meter,', 'called the', 'Park-O-Meter.', 'On July 16,', '1935,', 'the first meters', 'were installed in', 'Oklahoma City.', 'Drivers now had', 'to insert coins', 'to park for', 'a limited amount', 'of time.', 'Some people', 'hated the idea,', 'arguing that cities', 'were charging them', 'to use', 'public streets.', 'But the invention', 'quickly spread', 'across America,', 'and eventually,', 'parking meters', 'became a normal', 'part of', 'everyday life.', 'Would you rather', 'pay to park,', 'or drive around', 'forever', 'looking for', 'a free spot?']
KEY = {1: {'parking', 'meter'}, 3: {'1935,'}, 7: {'forever.'}, 10: {'cars,'}, 12: {'space', 'parking'}, 15: {'problem.'}, 17: {'carl', 'magee'}, 19: {'unusual'}, 21: {'first'}, 24: {'park-o-meter.'}, 25: {'16,', 'july'}, 27: {'first', 'meters'}, 29: {'oklahoma', 'city.'}, 31: {'coins'}, 33: {'limited'}, 36: {'hated'}, 38: {'charging'}, 40: {'streets.', 'public'}, 42: {'spread'}, 43: {'america,'}, 46: {'normal'}, 48: {'everyday', 'life.'}, 50: {'pay'}, 54: {'spot?', 'free'}}
DUR = 52.4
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
