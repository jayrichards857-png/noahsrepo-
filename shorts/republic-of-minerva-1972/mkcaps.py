# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['In 1972,', 'a wealthy businessman', 'tried to create', 'his own country', 'on a tiny reef', 'in the middle of', 'the Pacific Ocean.', 'His name was', 'Michael Oliver,', 'and he had', 'a strange plan.', 'He wanted to build', 'a new nation', 'with no taxes', 'and very little', 'government control.', 'But there was', 'one problem.', 'The land he chose', "wasn't even", 'above the ocean.', 'So his team', 'transported sand', 'from Australia', 'and dumped it', 'onto the', 'Minerva reefs,', 'creating', 'artificial land.', 'They raised a flag,', 'created their', 'own currency,', 'and declared', 'independence on', 'January 19th,', '1972.', 'They called it', 'the Republic', 'of Minerva.', 'But nearby Tonga', "wasn't going to", 'accept a brand', 'new country', 'appearing on', 'its doorstep.', 'Tonga claimed', 'the reefs,', 'sent an expedition,', 'and took control', 'of the area.', 'The Republic', 'of Minerva', 'was finished', 'within months.', 'Imagine trying', 'to create your', 'own country', 'only for another', 'nation to', 'shut it down.', 'If you could', 'build your own', 'country anywhere', 'in the world,', 'where would you', 'put it?']
KEY = {0: {'1972,'}, 1: {'wealthy'}, 3: {'country'}, 4: {'tiny'}, 6: {'pacific'}, 8: {'oliver,', 'michael'}, 10: {'strange'}, 12: {'nation'}, 13: {'taxes'}, 15: {'control.'}, 17: {'problem.'}, 19: {'even'}, 20: {'above'}, 22: {'sand'}, 23: {'australia'}, 24: {'dumped'}, 26: {'minerva'}, 28: {'artificial'}, 29: {'flag,'}, 31: {'currency,'}, 33: {'independence'}, 34: {'19th,'}, 35: {'1972.'}, 38: {'minerva.'}, 39: {'tonga'}, 42: {'country'}, 44: {'doorstep.'}, 46: {'reefs,'}, 47: {'expedition,'}, 48: {'control'}, 52: {'finished'}, 53: {'months.'}, 56: {'own', 'country'}, 59: {'down.'}, 61: {'own'}, 62: {'anywhere'}, 64: {'where'}}
DUR = 55.4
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
