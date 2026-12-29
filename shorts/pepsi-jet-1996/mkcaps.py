# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['A man once', 'tried to buy', 'a fighter jet', 'from Pepsi,', 'and when', 'they refused,', 'he took them', 'to court.', 'Back in 1995,', 'Pepsi launched', 'a promotion', 'where customers', 'collected points', 'from soda bottles', 'to redeem prizes.', 'But one commercial', 'showed something', 'unbelievable.', 'A teenager', 'arriving at school', 'in a military jet,', 'supposedly worth', '7 million', 'Pepsi points.', 'John Leonard', 'saw an opportunity.', 'Instead of collecting', 'millions of points', 'by buying soda,', 'he gathered', 'the money', 'to purchase them.', 'He even mailed', 'Pepsi a check', 'for over', '$700,000.', 'But Pepsi', 'rejected his order,', 'saying the jet', 'was never', 'an actual prize.', 'So Leonard sued.', 'In 1999,', 'a judge ruled', 'that no', 'reasonable person', 'would believe', 'the commercial', 'was a serious offer.', 'Leonard appealed,', 'but lost again', 'in 2000.', 'He never got', 'his jet.', 'Would you', 'have tried', 'the same thing?']
KEY = {2: {'fighter', 'jet'}, 5: {'refused,'}, 7: {'court.'}, 8: {'1995,'}, 10: {'promotion'}, 12: {'points'}, 14: {'prizes.'}, 17: {'unbelievable.'}, 20: {'military', 'jet,'}, 22: {'million', '7'}, 24: {'leonard', 'john'}, 25: {'opportunity.'}, 27: {'millions'}, 30: {'money'}, 33: {'check'}, 35: {'$700,000.'}, 37: {'rejected'}, 39: {'never'}, 41: {'sued.'}, 42: {'1999,'}, 43: {'judge'}, 45: {'reasonable'}, 48: {'serious', 'offer.'}, 49: {'appealed,'}, 50: {'lost'}, 51: {'2000.'}, 52: {'never'}, 53: {'jet.'}, 56: {'same'}}
DUR = 49.6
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
