# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['People were stealing', 'millions of dollars', 'worth of maple syrup', 'from Canada.', 'But the craziest part?', 'They were replacing it', 'with water.', 'It sounds ridiculous,', 'but this actually happened.', 'In 2011,', 'a massive', 'maple syrup reserve', 'in Quebec', 'became the target', 'of a secret theft.', 'The thieves found a way', 'to siphon syrup', 'out of enormous barrels', 'and replace it', 'with water,', 'making it look like', 'nothing was missing.', "But they weren't stealing", 'just a few bottles.', 'They were taking', 'thousands of tons', 'of syrup', 'worth millions', 'of dollars.', 'For months,', 'the operation', 'went unnoticed.', 'Then, investigators', 'discovered', 'what was happening,', 'uncovering one', 'of the strangest thefts', 'in Canadian history.', 'By the time it was over,', 'around 3,000 tons', 'of maple syrup', 'had disappeared.', 'And just like that,', 'Canada had experienced', 'one of its sweetest', 'and most ridiculous', 'criminal schemes.']
KEY = {0: {'stealing'}, 1: {'millions'}, 2: {'syrup'}, 3: {'canada.'}, 4: {'craziest'}, 6: {'water.'}, 7: {'ridiculous,'}, 8: {'actually'}, 9: {'2011,'}, 10: {'massive'}, 11: {'reserve'}, 12: {'quebec'}, 13: {'target'}, 14: {'secret', 'theft.'}, 15: {'thieves'}, 16: {'siphon'}, 17: {'enormous', 'barrels'}, 19: {'water,'}, 21: {'nothing', 'missing.'}, 22: {"weren't"}, 23: {'bottles.'}, 25: {'tons', 'thousands'}, 27: {'millions'}, 29: {'months,'}, 31: {'unnoticed.'}, 32: {'investigators'}, 33: {'discovered'}, 36: {'strangest', 'thefts'}, 37: {'canadian'}, 39: {'3,000', 'tons'}, 41: {'disappeared.'}, 42: {'just'}, 43: {'canada'}, 44: {'sweetest'}, 45: {'ridiculous'}, 46: {'criminal', 'schemes.'}}
DUR = 53.6
caps, i = [], 0
for ci, text in enumerate(CH):
    toks = text.split(); ws = W[i:i + len(toks)]; i += len(toks)
    assert [re.sub(r'\W', '', a).lower() for a in toks] == [re.sub(r'\W', '', w['word']).lower() for w in ws], (text, [w['word'] for w in ws])
    words = []
    for w in ws:
        s = round(w['start'], 2)
        if words and s < words[-1]['s']: s = words[-1]['s']
        words.append({'w': w['word'], 's': s, 'e': round(w['end'], 2), 'k': w['word'].lower() in KEY.get(ci, set())})
    caps.append({'words': words, 's': round(max(0, ws[0]['start'] - 0.12), 2), 'end_w': ws[-1]['end']})
assert i == len(W), (i, len(W))
for k, c in enumerate(caps):
    nxt = caps[k + 1]['s'] if k + 1 < len(caps) else 1e9
    c['e'] = round(nxt if nxt - c['end_w'] < 0.6 else c['end_w'] + 0.16, 2); del c['end_w']
json.dump(caps, open('captions.json', 'w'))
print(len(caps), 'caption chunks; last ends', caps[-1]['e'])
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'narration.mp3', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(DUR * 30)
rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
a = np.clip(rms / np.percentile(rms[rms > 0], 95), 0, 1); a[a < 0.08] = 0
a = np.convolve(a, [0.25, 0.5, 0.25], 'same')
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
