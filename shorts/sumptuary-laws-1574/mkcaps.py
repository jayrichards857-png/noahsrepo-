# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ['Imagine being told', "you couldn't wear", 'certain clothes', "because you weren't", 'rich enough.', 'Hundreds of years ago,', 'governments', 'across Europe', 'introduced something', 'called', 'sumptuary laws.', 'These rules controlled', 'what people could wear', 'based on their', 'social class.', 'In some places,', 'ordinary people', "couldn't wear", 'expensive fabrics,', 'certain colors,', 'or luxurious', 'decorations reserved', 'for the wealthy.', 'The goal was', 'to keep social classes', 'separate', 'and stop people', 'from dressing above', 'their position.', 'Breaking these rules', 'could even lead', 'to fines.', 'Basically,', 'your outfit', 'could actually', 'get you into trouble.']
KEY = {1: {"couldn't"}, 2: {'clothes'}, 4: {'rich'}, 5: {'hundreds'}, 7: {'europe'}, 10: {'sumptuary', 'laws.'}, 11: {'controlled'}, 12: {'wear'}, 14: {'social', 'class.'}, 16: {'ordinary'}, 18: {'expensive', 'fabrics,'}, 19: {'colors,'}, 21: {'decorations'}, 22: {'wealthy.'}, 24: {'classes'}, 25: {'separate'}, 26: {'stop'}, 27: {'above'}, 28: {'position.'}, 29: {'breaking'}, 31: {'fines.'}, 33: {'outfit'}, 35: {'trouble.'}}
DUR = 38.0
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
