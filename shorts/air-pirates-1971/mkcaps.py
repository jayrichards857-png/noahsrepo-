# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ['In the 1970s,', 'a group of cartoonists', 'decided to use', 'Mickey Mouse', 'in a very', 'unusual way.', 'They created', 'underground comic books', 'showing Disney characters', 'in adult', 'counterculture stories.', "Disney wasn't happy.", 'In 1971,', 'the company took', 'the artists to court,', 'accusing them of', 'copyright infringement.', 'The cartoonists argued', 'their work was parody', 'and should be protected', 'as free expression.', 'But in 1978,', 'a federal appeals court', 'ruled against them', 'on the copyright issue.', 'The court said', 'they had copied', 'too much', "of Disney's", 'protected characters.', 'It became', 'a famous legal battle', 'over how far', 'parody can go.', 'And it all started', 'with Mickey Mouse.']
KEY = {0: {'1970s,'}, 1: {'cartoonists'}, 3: {'mickey', 'mouse'}, 5: {'unusual'}, 7: {'underground'}, 8: {'disney'}, 10: {'counterculture'}, 11: {"wasn't"}, 12: {'1971,'}, 14: {'court,'}, 16: {'copyright'}, 18: {'parody'}, 20: {'free'}, 21: {'1978,'}, 23: {'against'}, 24: {'copyright'}, 26: {'copied'}, 27: {'too', 'much'}, 29: {'protected'}, 31: {'battle'}, 32: {'far'}, 33: {'parody'}, 34: {'started'}, 35: {'mickey', 'mouse.'}}
DUR = 44.2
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
