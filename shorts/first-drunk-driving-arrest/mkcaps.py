# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['In 1897,', 'a taxi driver', 'made history', 'after crashing his cab', 'while intoxicated.', 'His name was', 'George Smith,', 'and he was driving', 'through London', "in one of the world's", 'earliest electric taxis.', 'On September 10th,', 'his cab suddenly swerved', 'across the road', 'and crashed', 'into a building', 'on New Bond Street.', 'A police officer', 'stopped him', 'and discovered he', 'was intoxicated.', 'Smith admitted', 'what happened,', 'pleaded guilty', 'in court,', 'and was fined', '20 shillings.', "But here's what made", 'this incident historic.', 'George Smith became', 'the first person recorded', 'as being arrested', 'and prosecuted', 'for drunk driving,', 'and this happened', 'just weeks after', 'electric taxis', 'first appeared', "on London's streets."]
KEY = {0: {'1897,'}, 1: {'driver', 'taxi'}, 2: {'history'}, 3: {'crashing'}, 4: {'intoxicated.'}, 6: {'smith,', 'george'}, 8: {'london'}, 10: {'taxis.', 'electric'}, 11: {'september', '10th,'}, 12: {'swerved'}, 14: {'crashed'}, 16: {'street.', 'new', 'bond'}, 17: {'police', 'officer'}, 20: {'intoxicated.'}, 21: {'admitted'}, 23: {'guilty'}, 25: {'fined'}, 26: {'20', 'shillings.'}, 28: {'historic.'}, 30: {'first'}, 31: {'arrested'}, 32: {'prosecuted'}, 33: {'drunk', 'driving,'}, 35: {'weeks'}, 36: {'electric', 'taxis'}, 38: {"london's", 'streets.'}}
DUR = 42.8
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
