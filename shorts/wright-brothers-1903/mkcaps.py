# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['Before airplanes existed,', 'traveling across', 'the world', 'could take weeks', 'or even months.', 'Then, two brothers', 'changed everything.', 'Wilbur and Orville Wright', "weren't", 'professional pilots.', 'They were', 'bicycle mechanics', 'from Ohio', 'who became obsessed', 'with the idea', 'of human flight.', 'For years,', 'they studied birds,', 'built gliders,', 'and experimented', 'with different designs.', 'Then, on', 'December 17, 1903,', 'they traveled', 'to Kitty Hawk,', 'North Carolina', 'to test', 'their invention.', 'Their aircraft,', 'called the', 'Wright Flyer,', 'finally lifted', 'off the ground.', 'Orville controlled', 'the first flight,', 'which lasted just', '12 seconds', 'and covered', '120 feet.', "But that wasn't", 'the end.', 'The brothers made', 'three more flights', 'that same day,', 'with the longest', 'lasting', '59 seconds.', 'Their achievement', 'helped launch', 'the age of', 'powered aviation.', 'And today,', 'millions of people', 'travel by airplane', 'every single day.']
KEY = {0: {'airplanes', 'airplanes.', 'airplanes,'}, 3: {'weeks', 'weeks.', 'weeks,'}, 4: {'months.', 'months', 'months,'}, 6: {'everything', 'everything,', 'everything.'}, 7: {'wright.', 'wright', 'wright,'}, 9: {'pilots.', 'pilots', 'pilots,'}, 11: {'bicycle.', 'bicycle,', 'bicycle'}, 13: {'obsessed,', 'obsessed', 'obsessed.'}, 15: {'flight.', 'flight,', 'flight'}, 17: {'birds,', 'birds', 'birds.'}, 18: {'gliders.', 'gliders,', 'gliders'}, 20: {'designs.', 'designs', 'designs,'}, 22: {'1903', '1903.', '1903,'}, 24: {'hawk.', 'hawk', 'hawk,'}, 27: {'invention', 'invention,', 'invention.'}, 30: {'flyer.', 'flyer,', 'flyer'}, 31: {'lifted', 'lifted.', 'lifted,'}, 34: {'first,', 'first.', 'first'}, 36: {'12.', 'seconds.', '12', 'seconds,', 'seconds', '12,'}, 38: {'120.', 'feet.', 'feet', '120', '120,', 'feet,'}, 40: {'end', 'end,', 'end.'}, 42: {'three,', 'three', 'three.'}, 46: {'59,', 'seconds.', '59.', 'seconds,', 'seconds', '59'}, 50: {'aviation.', 'aviation', 'aviation,'}, 52: {'millions,', 'millions', 'millions.'}, 54: {'every,', 'day,', 'single.', 'day', 'every', 'single,', 'day.', 'every.', 'single'}}
DUR = 51.6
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
