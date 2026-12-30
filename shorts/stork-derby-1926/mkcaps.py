# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['Imagine competing', 'against other', 'women', 'for one reason,', 'to have', 'more babies', 'than anyone else.', 'And the prize?', 'A massive', 'fortune.', 'In 1926,', 'a wealthy Toronto', 'businessman named', 'Charles Vance Millar', 'died and left', 'behind one of', 'the strangest wills', 'in history.', 'He promised', 'his fortune', 'to the Toronto', 'woman who gave', 'birth to', 'the most children', 'over the next', '10 years.', 'When news spread,', 'women across', 'the city', 'became part of', 'what newspapers', 'called the', 'Great Stork Derby.', 'As the years', 'passed,', 'newspapers followed', 'the families', 'competing for', 'the money,', 'and the unusual', 'contest became', 'a national', 'sensation.', 'But when the', '10 years ended', 'in 1936,', 'something', 'unexpected', 'happened.', 'Four women', 'were tied,', 'each having', 'nine children', 'during the contest.', 'Instead of', 'one winner,', 'they split', 'the fortune.', "A millionaire's", 'bizarre final joke', 'had turned into', "one of Canada's", 'strangest', 'competitions.', 'Would you', 'believe this', 'actually', 'happened?']
KEY = {0: {'competing'}, 5: {'more', 'babies'}, 9: {'fortune.'}, 10: {'1926,'}, 13: {'vance', 'millar', 'charles'}, 16: {'strangest', 'wills'}, 19: {'fortune'}, 23: {'most', 'children'}, 25: {'years.', '10'}, 27: {'women'}, 32: {'derby.', 'great', 'stork'}, 35: {'newspapers'}, 38: {'money,'}, 41: {'national'}, 42: {'sensation.'}, 45: {'1936,'}, 47: {'unexpected'}, 49: {'women', 'four'}, 50: {'tied,'}, 52: {'children', 'nine'}, 56: {'split'}, 57: {'fortune.'}, 59: {'joke'}, 61: {"canada's"}, 62: {'strangest'}, 65: {'believe'}, 66: {'actually'}}
DUR = 54.8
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
