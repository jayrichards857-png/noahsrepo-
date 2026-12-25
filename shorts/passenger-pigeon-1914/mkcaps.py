# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ['Imagine looking up', 'and watching millions of birds', 'completely block out', 'the sun.', 'In the 1800s,', 'passenger pigeons', 'traveled across North America', 'in enormous flocks.', 'In 1855,', 'people in Columbus, Ohio', 'witnessed a flock', 'so massive', 'that it reportedly', 'darkened the sky.', 'The birds were', 'everywhere,', 'covering trees,', 'rooftops,', 'and fields', 'as they passed overhead.', 'Some flocks were so enormous', 'that they could take hours', 'to completely pass.', 'At one point,', 'passenger pigeons were believed', 'to number in the billions.', 'But humans hunted them', 'on an enormous scale,', 'while their natural habitats', 'continued disappearing.', 'Their population collapsed', 'so dramatically', 'that the species', 'eventually became extinct.', 'In 1914,', 'the last known', 'passenger pigeon,', 'named Martha,', 'died in a zoo.', 'An animal', 'that once darkened', 'entire skies', 'was gone', 'forever.']
KEY = {1: {'millions'}, 3: {'sun.'}, 5: {'pigeons'}, 7: {'enormous'}, 8: {'1855,'}, 9: {'columbus,'}, 11: {'massive'}, 13: {'darkened'}, 15: {'everywhere,'}, 16: {'trees,'}, 17: {'rooftops,'}, 18: {'fields'}, 21: {'hours'}, 25: {'billions.'}, 26: {'hunted'}, 27: {'enormous'}, 28: {'habitats'}, 29: {'disappearing.'}, 30: {'collapsed'}, 33: {'extinct.'}, 34: {'1914,'}, 36: {'pigeon,'}, 37: {'martha,'}, 38: {'zoo.'}, 40: {'darkened'}, 42: {'gone'}, 43: {'forever.'}}
DUR = 55.0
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
