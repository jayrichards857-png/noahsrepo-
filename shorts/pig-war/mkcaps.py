# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['In 1859,', 'one pig', 'nearly caused a war', 'between America and Britain.', 'It all started', 'when an American farmer', 'caught a pig', 'eating his potatoes.', 'Angry,', 'he shot it.', 'But the pig belonged', 'to a British company,', "and Britain wasn't happy.",
      'The argument quickly', 'turned into a much', 'bigger problem.', 'Both Britain and America', 'claimed ownership', 'of the island.', 'Soon,', 'American soldiers arrived,', 'and British warships', 'surrounded the area.', 'For months,', 'both sides prepared', 'for a conflict', 'that could have started', 'a war between two nations.',
      "But here's", 'the crazy part.', 'Not a single shot', 'was fired.', 'Instead,', 'both countries agreed', 'to peacefully settle', 'the dispute.', 'In 1872,', 'the island was officially', 'awarded to', 'the United States.', 'And the only casualty', 'of the entire', 'pig war?', 'The pig.']
KEY = {0: {'1859,'}, 1: {'pig'}, 2: {'war'}, 3: {'america', 'britain.'}, 5: {'american'}, 6: {'pig'}, 7: {'potatoes.'}, 8: {'angry,'}, 9: {'shot'}, 11: {'british'}, 12: {'britain'}, 15: {'bigger'}, 17: {'ownership'}, 18: {'island.'},
       20: {'soldiers'}, 21: {'warships'}, 23: {'months,'}, 27: {'war'}, 29: {'crazy'}, 30: {'single', 'shot'}, 34: {'peacefully'}, 36: {'1872,'}, 37: {'officially'}, 39: {'united', 'states.'}, 40: {'casualty'}, 42: {'pig'}, 43: {'pig.'}}
DUR = 48.6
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
