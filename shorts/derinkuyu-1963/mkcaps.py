# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ['A man', 'knocked down a wall', 'in his basement', 'and discovered', 'an entire', 'underground city.', 'In 1963,', 'a homeowner in Turkey', 'was renovating his house', 'when he uncovered', 'a hidden passage', 'behind a wall.', "But this wasn't", 'an ordinary basement.', 'It led to', 'Derinkuyu,', 'an enormous', 'underground city', 'stretching multiple levels', 'beneath the ground.', 'It contained tunnels,', 'kitchens,', 'storage rooms,', 'wells,', 'and even', 'underground churches.', 'Thousands of people', 'could shelter there,', 'protected by', 'massive stone doors', 'that could be rolled', 'across entrances', 'to block intruders.', 'The city was', 'deep enough to contain', 'entire communities', 'underground.', 'And the craziest part?', 'People had been living', 'above this hidden world', 'for centuries', 'without knowing', 'what was beneath', 'their homes.']
KEY = {1: {'wall'}, 2: {'basement'}, 5: {'city.', 'underground'}, 6: {'1963,'}, 7: {'turkey'}, 10: {'hidden'}, 11: {'wall.'}, 13: {'ordinary'}, 15: {'derinkuyu,'}, 17: {'underground'}, 18: {'multiple'}, 19: {'beneath'}, 20: {'tunnels,'}, 21: {'kitchens,'}, 22: {'storage'}, 23: {'wells,'}, 25: {'churches.'}, 26: {'thousands'}, 29: {'stone', 'doors'}, 30: {'rolled'}, 32: {'intruders.'}, 34: {'deep'}, 35: {'communities'}, 37: {'craziest'}, 39: {'hidden'}, 40: {'centuries'}, 41: {'without'}, 42: {'beneath'}, 43: {'homes.'}}
DUR = 47.6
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
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'narration.mp3', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(DUR * 30)
rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
a = np.clip(rms / np.percentile(rms[rms > 0], 95), 0, 1); a[a < 0.08] = 0
a = np.convolve(a, [0.25, 0.5, 0.25], 'same')
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
