# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['This man created', 'his own country', 'in the middle of America,', 'complete with its own', 'president,', 'military,', 'and even a war', 'against another country.', 'His name is Kevin Baugh,', 'and his country is called', 'the Republic of Molossia.', 'Located in', 'the Nevada desert,', 'Molossia looks like', 'an ordinary piece of land.', 'But Kevin runs it', 'like an actual nation.', 'It has its own flag,', 'currency,', 'passports,', 'government,', 'and even national holidays.', "But here's where", 'things get even crazier.', 'Molossia officially claims', 'to be at war', 'with East Germany,', 'a country that stopped', 'existing in 1990.', 'Kevin says the conflict', 'dates back decades.', 'And although Molossia', "isn't recognized", 'as an independent country', 'by the United States,', "that hasn't stopped Kevin", 'from running', 'his own little nation.', 'Imagine driving', 'through Nevada', 'and accidentally crossing', 'an international border.']
KEY = {1: {'own', 'country'}, 2: {'america,'}, 4: {'president,'}, 5: {'military,'}, 6: {'war'}, 8: {'kevin', 'baugh,'}, 10: {'molossia.'}, 12: {'nevada', 'desert,'}, 14: {'ordinary'}, 16: {'actual', 'nation.'}, 17: {'flag,'}, 18: {'currency,'}, 19: {'passports,'}, 20: {'government,'}, 21: {'holidays.'}, 23: {'crazier.'}, 24: {'officially'}, 25: {'war'}, 26: {'east', 'germany,'}, 28: {'1990.'}, 30: {'decades.'}, 32: {"isn't", 'recognized'}, 34: {'united', 'states,'}, 37: {'little', 'nation.'}, 39: {'nevada'}, 40: {'accidentally'}, 41: {'international', 'border.'}}
DUR = 53.6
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
