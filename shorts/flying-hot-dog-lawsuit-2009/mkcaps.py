# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {'slugger,': 'Sluggerrr,'}   # the team's own spelling, three r's
DROP = set()
CH = ['A baseball fan', 'once sued', 'a professional', 'baseball team', 'after its mascot', 'hit him', 'with a flying', 'hot dog.', 'In 2009,', 'John Coomer', 'was watching', 'a Kansas City', 'Royals game', 'when their mascot,', 'Slugger,', 'started throwing', 'hot dogs', 'into the crowd.', 'One hit Coomer', 'in the face,', 'causing an injury', 'that eventually led', 'to a detached', 'retina.', 'Coomer decided', 'to sue the team,', 'claiming the mascot', 'had been careless.', 'But the Royals', 'argued that fans', 'should expect', 'unexpected things', 'at a baseball game.', 'The case reached', 'the Missouri', 'Supreme Court', 'in 2014,', 'where judges ruled', 'that getting hit', "by a mascot's", 'hot dog', "wasn't an ordinary", 'risk of attending', 'a game.', 'The case went', 'back to trial,', 'but the story', 'had another twist.', 'In 2015,', 'a jury found', 'neither Coomer', 'nor the Royals', 'responsible.', 'A simple', 'mascot stunt', 'had turned into', 'a six-year', 'legal battle.', 'Would you have', 'sued the team,', 'or just', 'laughed it off?']
KEY = {0: {'fan'}, 1: {'sued'}, 4: {'mascot'}, 6: {'flying'}, 7: {'dog.', 'hot'}, 8: {'2009,'}, 9: {'coomer', 'john'}, 12: {'royals'}, 14: {'slugger,'}, 16: {'hot', 'dogs'}, 19: {'face,'}, 20: {'injury'}, 22: {'detached'}, 23: {'retina.'}, 25: {'sue'}, 27: {'careless.'}, 28: {'royals'}, 31: {'unexpected'}, 35: {'supreme', 'court'}, 36: {'2014,'}, 37: {'ruled'}, 40: {'hot', 'dog'}, 41: {"wasn't", 'ordinary'}, 42: {'risk'}, 45: {'trial,'}, 47: {'twist.'}, 48: {'2015,'}, 49: {'jury'}, 50: {'neither'}, 52: {'responsible.'}, 54: {'stunt'}, 56: {'six-year'}, 57: {'battle.'}, 59: {'sued'}, 61: {'laughed'}}
DUR = 57.6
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
