# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['Before airplanes existed,', 'the American', 'Civil War', 'had armies using', 'balloons to spy', 'on their enemies.', 'In 1861,', 'a balloonist named', 'Thaddeus Lowe', 'convinced President', 'Abraham Lincoln', 'that balloons', 'could give soldiers', 'a huge advantage.', 'Lowe was appointed', 'chief aeronaut', "of the Union Army's", 'Balloon Corps.', 'He and his crew', 'climbed hundreds', 'of feet', 'into the air,', 'observing', 'enemy movements', 'from above.', "But here's what", 'made it even', 'crazier.', 'They could send', 'messages back', 'to the ground', 'using telegraph', 'equipment', 'connected to', 'their balloons.', 'This gave', 'commanders', 'information', "they couldn't", 'easily get from', 'the battlefield.', 'The balloons', 'were used during', 'several major', 'campaigns,', 'helping the Union', 'observe enemy', 'positions.', 'But, by 1863,', 'the Balloon Corps', 'had stopped', 'operating.', 'Long before', 'military aircraft', 'existed,', 'these balloons', 'were already', 'changing how', 'armies gathered', 'information.']
KEY = {0: {'airplanes'}, 2: {'civil', 'war'}, 4: {'spy'}, 6: {'1861,'}, 8: {'lowe', 'thaddeus'}, 10: {'lincoln'}, 13: {'huge'}, 15: {'chief', 'aeronaut'}, 17: {'balloon', 'corps.'}, 19: {'hundreds'}, 23: {'enemy'}, 27: {'crazier.'}, 29: {'messages'}, 31: {'telegraph'}, 36: {'commanders'}, 40: {'battlefield.'}, 44: {'campaigns,'}, 46: {'enemy'}, 48: {'1863,'}, 50: {'stopped'}, 53: {'aircraft'}, 55: {'balloons'}, 57: {'changing'}, 59: {'information.'}}
DUR = 55.2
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
