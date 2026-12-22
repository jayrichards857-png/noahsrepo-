# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['This man survived', 'not one,', 'but two', 'atomic bombings.', 'His name was', 'Tsutomu Yamaguchi.', 'In August 1945,', 'he was working', 'in Hiroshima', 'when an atomic bomb', 'exploded over the city.', 'Despite suffering', 'serious injuries,', 'he managed to', 'return home', 'to Nagasaki.', 'But just three days later,', 'another atomic bomb', 'struck.', 'And incredibly,', 'Yamaguchi survived', 'that bombing too.', 'He eventually recovered', 'and returned to his', 'engineering career.', 'Years later', 'he began sharing', 'his story', 'and speaking out', 'against nuclear weapons.', 'In 2009,', 'Japan officially', 'recognized him', 'as a survivor of', 'both atomic bombings.', 'He lived through', "two of history's", 'darkest moments', 'and spent his final years', 'making sure', 'the world never forgot.']
KEY = {0: {'survived'}, 1: {'one,'}, 2: {'two'}, 3: {'bombings.', 'atomic'}, 5: {'yamaguchi.', 'tsutomu'}, 6: {'1945,'}, 8: {'hiroshima'}, 9: {'atomic', 'bomb'}, 10: {'exploded'}, 12: {'injuries,'}, 14: {'home'}, 15: {'nagasaki.'}, 16: {'three', 'days'}, 17: {'atomic', 'bomb'}, 18: {'struck.'}, 20: {'survived'}, 21: {'too.'}, 22: {'recovered'}, 24: {'engineering'}, 27: {'story'}, 28: {'out', 'speaking'}, 29: {'nuclear', 'weapons.'}, 30: {'2009,'}, 31: {'officially'}, 32: {'recognized'}, 33: {'survivor'}, 34: {'both'}, 36: {'two'}, 37: {'darkest'}, 39: set(), 40: {'never', 'forgot.'}}
DUR = 50.0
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
