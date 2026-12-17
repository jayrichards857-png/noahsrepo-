# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['A deadly disease', 'was spreading through', 'an Alaskan town,', 'and the people were', 'running out of medicine.', 'The only remaining supply', 'was hundreds of miles away,', 'and with massive snowstorms', 'making travel', 'nearly impossible,',
      'sled dogs were', 'their only hope.', 'This happened in 1925,', 'when 20 teams', 'of dogs and their drivers', 'raced across Alaska', 'to deliver the medicine.', 'One dog, named Togo,', 'helped lead one of', 'the longest and toughest', 'parts of the journey.',
      'But the final stretch', 'belonged to another dog,', 'Balto.', 'On February 2nd,', "Balto's team", 'finally reached Nome', 'with the life-saving medicine.', 'The mission', 'was a success.', 'Balto became famous', 'across America,', 'but behind his story', 'were dozens of dogs', 'and drivers', 'who helped save the town.']
KEY = {0: {'deadly', 'disease'}, 2: {'alaskan'}, 4: {'medicine.'}, 6: {'hundreds'}, 7: {'snowstorms'}, 9: {'impossible,'}, 10: {'sled', 'dogs'}, 11: {'hope.'}, 12: {'1925,'}, 13: {'20'}, 15: {'raced'}, 17: {'togo,'},
       19: {'longest', 'toughest'}, 21: {'final'}, 23: {'balto.'}, 24: {'february', '2nd,'}, 26: {'nome'}, 27: {'life-saving'}, 29: {'success.'}, 30: {'famous'}, 33: {'dozens'}, 35: {'save'}}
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
