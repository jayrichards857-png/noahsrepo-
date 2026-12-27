# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['In 1954,', 'a nuclear test', 'in the Pacific', 'became far more', 'powerful than', 'American scientists', 'expected.', 'It was called', 'Castle Bravo,', 'and it took place', 'at Bikini Atoll', 'in the', 'Marshall Islands.', 'The United States', 'was testing', 'a new type of', 'nuclear weapon', 'during the', 'Cold War,', 'but the explosion', 'was much more powerful', 'than predicted.', 'Radioactive fallout', 'spread across', 'nearby islands', 'and the', 'surrounding ocean.', 'Local communities', 'were exposed to', 'dangerous radiation,', 'and people', 'had to leave', 'their homes.', 'The fallout', 'also affected', 'a Japanese', 'fishing boat', 'called the', 'Daigo Fukuryu Maru.', 'The incident', 'caused international', 'outrage', 'and raised', 'serious concerns', 'about nuclear', 'testing.', 'Castle Bravo', 'became one of', 'the most infamous', 'nuclear tests', 'in history,', 'and its', 'consequences', 'lasted long after', 'the explosion', 'was over.']
KEY = {0: {'1954,'}, 1: {'nuclear'}, 4: {'powerful'}, 6: {'expected.'}, 8: {'castle', 'bravo,'}, 10: {'bikini'}, 12: {'marshall', 'islands.'}, 16: {'weapon'}, 18: {'cold', 'war,'}, 20: {'powerful'}, 22: {'radioactive'}, 24: {'islands'}, 26: {'ocean.'}, 29: {'radiation,'}, 31: {'leave'}, 36: {'fishing'}, 38: {'maru.', 'fukuryu', 'daigo'}, 41: {'outrage'}, 43: {'concerns'}, 45: {'testing.'}, 46: {'bravo', 'castle'}, 48: {'infamous'}, 50: {'history,'}, 52: {'consequences'}, 53: {'long', 'after'}}
DUR = 46.8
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
