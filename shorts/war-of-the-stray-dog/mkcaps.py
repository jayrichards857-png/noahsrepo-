# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['This dog', 'was the reason', 'two countries', 'almost went to war.', "Here's how.", 'Back in 1925,', 'a Greek soldier', 'was reportedly', 'chasing his dog',
      'near the border', 'with Bulgaria.', 'But the story', 'took a shocking turn', 'when a border incident', 'broke out', 'and shots were fired.', 'Suddenly,',
      'the situation', 'became much bigger', 'than anyone expected.', 'Greece sent troops', 'into Bulgaria,', 'turning the incident', 'into a serious',
      'international crisis.', 'But Bulgaria', 'refused to back down.', 'Instead,', 'it appealed to', 'the League of Nations,', 'asking them', 'to step in.',
      'The League ordered', 'Greece to withdraw,', 'and the troops', 'eventually left.', "And here's", 'the crazy part.', 'Historians', 'still debate',
      'whether the dog', 'actually started', 'the whole incident.', 'But one thing', 'is certain.', 'A small', 'border dispute', 'nearly turned', 'into a war',
      'between two countries,', 'proving just', 'how quickly', 'things can', 'spiral out of control.']
KEY = {0: {'dog'}, 2: {'two', 'countries'}, 3: {'war.'}, 5: {'1925,'}, 6: {'greek'}, 8: {'dog'}, 10: {'bulgaria.'}, 12: {'shocking'}, 15: {'shots', 'fired.'},
       18: {'bigger'}, 20: {'greece', 'troops'}, 21: {'bulgaria,'}, 24: {'international', 'crisis.'}, 25: {'bulgaria'}, 26: {'refused'}, 29: {'league', 'nations,'},
       32: {'league'}, 33: {'withdraw,'}, 35: {'left.'}, 37: {'crazy'}, 39: {'debate'}, 40: {'dog'}, 44: {'certain.'}, 46: {'dispute'}, 48: {'war'},
       51: {'quickly'}, 53: {'spiral', 'control.'}}
DUR = 56.0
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
