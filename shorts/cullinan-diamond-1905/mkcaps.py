# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['Imagine sending', 'one of the most', 'valuable diamonds', 'in history', 'through the', 'ordinary mail.', 'In 1905,', 'a miner named', 'Frederick Wells', 'discovered', 'a massive diamond', 'at a mine', 'in South Africa.', 'It weighed', 'an incredible', '3,106 carats,', 'making it', 'the largest', 'gem-quality', 'rough diamond', 'ever discovered.', 'But getting it', 'safely to England', 'was a serious', 'challenge.', 'So officials', 'came up with', 'a clever trick.', 'They placed', 'a fake diamond', 'aboard a', 'guarded ship,', 'making everyone', 'believe', 'the real treasure', 'was traveling', 'under heavy', 'protection.', 'Meanwhile,', 'the actual diamond', 'was secretly packed', 'into an', 'ordinary parcel', 'and sent through', 'the mail.', 'And it worked.', 'In 1907,', 'the Transvaal', 'government', 'bought the diamond', 'and presented it to', 'King Edward VII.', 'It was eventually', 'cut into several', 'famous gems,', 'including the', 'Great Star of Africa,', 'which now sits', 'in the British', 'crown jewels.']
KEY = {2: {'diamonds'}, 5: {'ordinary', 'mail.'}, 6: {'1905,'}, 8: {'frederick', 'wells'}, 10: {'massive'}, 12: {'south', 'africa.'}, 15: {'3,106'}, 17: {'largest'}, 22: {'england'}, 24: {'challenge.'}, 27: {'clever', 'trick.'}, 29: {'fake'}, 31: {'guarded'}, 34: {'real'}, 37: {'protection.'}, 39: {'actual'}, 40: {'secretly'}, 42: {'ordinary'}, 44: {'mail.'}, 45: {'worked.'}, 46: {'1907,'}, 49: {'bought'}, 51: {'king'}, 53: {'cut'}, 54: {'gems,'}, 56: {'star'}, 59: {'crown', 'jewels.'}}
DUR = 50.6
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
