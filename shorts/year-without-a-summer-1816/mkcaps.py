# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ['Imagine waking up', 'in July', 'and discovering', 'that winter', 'had returned.', 'In 1816,', 'parts of the world', 'experienced something', 'terrifying.', 'Summer temperatures', 'dropped,', 'frost damaged crops,', 'and snow fell', 'in places that', 'normally should have', 'been warm.', 'But what caused it?', 'The year before,', 'Mount Tambora', 'in Indonesia', 'erupted', 'in one of the most', 'powerful volcanic', 'eruptions in', 'recorded history.', 'The eruption sent', 'enormous amounts', 'of ash and', 'sulfur gases', 'into the atmosphere.', 'These particles', 'helped block sunlight', 'and cool parts', 'of the planet.', 'Across regions', 'of Europe', 'and North America,', 'harvests failed,', 'food became scarce,', 'and families struggled.', 'The year became', 'known as', 'the year without', 'a summer,', 'and it all began', 'with a volcano', 'thousands of miles', 'away.']
KEY = {1: {'july'}, 3: {'winter'}, 5: {'1816,'}, 8: {'terrifying.'}, 10: {'dropped,'}, 11: {'frost'}, 12: {'snow'}, 15: {'warm.'}, 16: {'caused'}, 17: {'before,'}, 18: {'mount', 'tambora'}, 20: {'erupted'}, 22: {'powerful'}, 24: {'history.'}, 27: {'ash'}, 28: {'sulfur'}, 31: {'sunlight'}, 32: {'cool'}, 35: {'europe'}, 36: {'north', 'america,'}, 37: {'failed,'}, 38: {'scarce,'}, 39: {'struggled.'}, 42: {'without'}, 43: {'summer,'}, 45: {'volcano'}, 46: {'thousands'}}
DUR = 51.0
caps, i = [], 0
for ci, text in enumerate(CH):
    toks = text.split(); ws = W[i:i + len(toks)]; i += len(toks)
    assert [re.sub(r'\W', '', a).lower() for a in toks] == [re.sub(r'\W', '', w['word']).lower() for w in ws], (text, [w['word'] for w in ws])
    words = []
    for w in ws:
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
