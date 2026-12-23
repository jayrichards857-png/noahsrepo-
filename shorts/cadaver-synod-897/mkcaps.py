# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ['Imagine', 'being put on trial', "after you're", 'already dead.', 'In the year 897,', 'Pope Stephen VI', 'ordered the body', 'of his predecessor,', 'Pope Formosus,', 'to be dug up', 'and brought into', 'a courtroom.', "But this wasn't", 'a normal trial.', 'Formosus was dressed', 'in his old', 'papal robes,', 'placed on a throne,', 'and accused of', 'breaking church laws.', 'A deacon was even', 'assigned to speak', 'on behalf', 'of the corpse.', 'Stephen declared him', 'guilty', 'and stripped him', 'of his papal status.', 'But the bizarre', 'decision caused', 'outrage in Rome,', 'and just months later,', 'Stephen himself', 'was overthrown', 'and imprisoned.', 'This became known as', 'the Cadaver Synod,', 'one of the strangest', 'trials in history.']
KEY = {1: {'trial'}, 3: {'already', 'dead.'}, 4: {'897,'}, 5: {'vi', 'stephen'}, 6: {'body'}, 8: {'formosus,'}, 9: {'dug'}, 11: {'courtroom.'}, 13: {'normal'}, 14: {'dressed'}, 16: {'robes,'}, 17: {'throne,'}, 18: {'accused'}, 19: {'laws.'}, 20: {'deacon'}, 21: {'speak'}, 23: {'corpse.'}, 25: {'guilty'}, 26: {'stripped'}, 27: {'papal'}, 28: {'bizarre'}, 30: {'outrage'}, 31: {'months'}, 33: {'overthrown'}, 34: {'imprisoned.'}, 36: {'synod,', 'cadaver'}, 37: {'strangest'}}
DUR = 43.6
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
