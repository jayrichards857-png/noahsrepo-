# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
# whisper put 'in' (after 'humanity') before 'humanity' ended; the segment break says it starts at about 51.7
for w in W:
    if w['word'] == 'in' and abs(w['start'] - 51.14) < 0.01: w['start'] = 51.72
CH = ['Imagine fighting', 'in a war,', 'then suddenly', 'celebrating Christmas', 'with the enemy.', 'In December 1914,', 'World War I', 'had turned Europe', 'into a battlefield.',
      'British and German', 'soldiers were trapped', 'in freezing trenches,', 'facing each other', "across no man's land.", 'But on Christmas Eve,', 'something unbelievable', 'happened.',
      'German soldiers', 'began singing', 'Christmas carols.', 'Then, British soldiers', 'heard them', 'and started', 'singing back.', 'Soon, soldiers', 'from both sides', 'climbed out',
      'of their trenches', 'and met', 'in the middle.', 'They shook hands,', 'exchanged', 'small gifts,', 'shared food,', 'and talked', 'like old friends.', 'Some even', 'played football',
      'together.', 'For a brief moment,', 'the war', 'seemed to disappear.', 'But the next day,', 'the fighting', 'returned.', 'And the', 'Christmas truce', 'became one', 'of the most',
      'extraordinary moments', 'of humanity', 'in the middle', 'of World War I.']
KEY = {1: {'war,'}, 3: {'christmas'}, 4: {'enemy.'}, 5: {'1914,'}, 8: {'battlefield.'}, 11: {'freezing'}, 13: {'no', "man's", 'land.'}, 14: {'christmas', 'eve,'}, 15: {'unbelievable'},
       18: {'singing'}, 19: {'carols.'}, 23: {'singing', 'back.'}, 25: {'both'}, 29: {'middle.'}, 30: {'shook', 'hands,'}, 32: {'gifts,'}, 33: {'food,'}, 35: {'friends.'},
       37: {'football'}, 41: {'disappear.'}, 43: {'fighting'}, 46: {'christmas', 'truce'}, 49: {'extraordinary'}, 50: {'humanity'}}
DUR = 57.0
caps, i = [], 0
for ci, text in enumerate(CH):
    toks = text.split(); ws = W[i:i + len(toks)]; i += len(toks)
    assert [re.sub(r'\W', '', a).lower() for a in toks] == [re.sub(r'\W', '', w['word']).lower() for w in ws], (text, [w['word'] for w in ws])
    # keep word times monotonic (whisper sometimes returns a word a little before the previous one)
    words = []
    for w in ws:
        s = round(w['start'], 2)
        if words and s < words[-1]['s']: s = words[-1]['s']
        words.append({'w': w['word'], 's': s, 'e': round(w['end'], 2), 'k': w['word'].lower() in KEY.get(ci, set())})
    caps.append({'words': words, 's': round(max(0, ws[0]['start'] - 0.12), 2), 'end_w': ws[-1]['end']})
assert i == len(W)
for k, c in enumerate(caps):
    nxt = caps[k + 1]['s'] if k + 1 < len(caps) else 1e9
    c['e'] = round(nxt if nxt - c['end_w'] < 0.6 else c['end_w'] + 0.16, 2); del c['end_w']
json.dump(caps, open('captions.json', 'w'))
print(len(caps), 'caption chunks; last ends', caps[-1]['e'])
# mouth amplitude
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'narration.mp3', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(DUR * 30)
rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
a = np.clip(rms / np.percentile(rms[rms > 0], 95), 0, 1); a[a < 0.08] = 0
a = np.convolve(a, [0.25, 0.5, 0.25], 'same')
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
