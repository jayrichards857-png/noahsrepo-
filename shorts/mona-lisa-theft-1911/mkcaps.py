# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {'perugia.': 'Peruggia.', 'perugia': 'Peruggia'}   # the transcriber's spelling, corrected
CH = ['On a Monday', 'morning in 1911,', "the world's", 'most famous painting', 'suddenly disappeared.', 'Someone had stolen', 'the Mona Lisa', 'right out of', 'the Louvre Museum', 'in Paris.', "But here's", 'the crazy part.', 'The thief was actually', 'a former museum', 'worker named', 'Vincenzo Perugia.', 'He had previously', 'worked at the Louvre', 'and knew the building.', 'After stealing', 'the painting,', 'he kept it hidden', 'for over two years.', 'Then, in December', '1913, he tried', 'to sell it to an', 'art dealer in Italy.', 'But the dealer', 'recognized', 'the painting', 'and contacted', 'the authorities.', 'Perugia was arrested', 'and the Mona Lisa', 'was finally recovered.', "And here's what makes", 'this even crazier.', 'The theft helped turn', 'the Mona Lisa', 'into one of', 'the most famous', 'paintings in', 'the entire world.']
KEY = {0: {'monday'}, 1: {'1911,'}, 3: {'famous'}, 4: {'disappeared.'}, 5: {'stolen'}, 6: {'mona', 'lisa'}, 8: {'louvre'}, 9: {'paris.'}, 11: {'crazy'}, 12: {'thief'}, 13: {'museum'}, 14: {'worker'}, 15: {'vincenzo', 'perugia.'}, 17: {'louvre'}, 18: {'knew'}, 21: {'hidden'}, 22: {'two', 'years.'}, 23: {'december'}, 24: {'1913,'}, 25: {'sell'}, 26: {'italy.'}, 28: {'recognized'}, 31: {'authorities.'}, 32: {'arrested'}, 33: {'mona', 'lisa'}, 34: {'recovered.'}, 36: {'crazier.'}, 37: {'theft'}, 38: {'mona', 'lisa'}, 40: {'famous'}, 42: {'entire', 'world.'}}
DUR = 49.0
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
