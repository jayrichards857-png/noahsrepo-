# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ['In 1991,', 'researchers at', 'Cambridge University', 'had a frustrating', 'problem.', 'Their coffee machine', 'was in another room,', 'and they kept', 'walking over', 'just to find', 'an empty pot.', 'So,', 'they came up with', 'a clever solution.', 'They connected a camera', 'to a computer,', 'allowing researchers', 'to check the coffee pot', 'from their desks.', 'Instead of wasting time', 'walking back and forth,', 'they could see exactly', 'how much coffee', 'was left.', 'That little experiment', 'became known as', 'the Trojan Room', 'Coffee Pot Camera.', 'When it connected', 'to the internet', 'in 1993,', 'people around the world', 'could watch', 'the coffee pot too.', 'And just like that,', 'a simple coffee problem', 'helped make', 'webcam history.']
KEY = {0: {'1991,'}, 2: {'cambridge'}, 3: {'frustrating'}, 6: {'another'}, 8: {'walking'}, 10: {'empty'}, 13: {'clever'}, 14: {'camera'}, 15: {'computer,'}, 17: {'coffee'}, 18: {'desks.'}, 20: {'back', 'forth,'}, 21: {'exactly'}, 22: {'coffee'}, 24: {'experiment'}, 26: {'trojan', 'room'}, 27: {'camera.'}, 29: {'internet'}, 30: {'1993,'}, 31: {'world'}, 33: {'coffee'}, 35: {'coffee'}, 37: {'webcam'}}
DUR = 42.0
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
