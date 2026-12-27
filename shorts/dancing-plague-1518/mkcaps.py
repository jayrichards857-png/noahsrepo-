# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['Imagine watching', 'an entire town', 'suddenly start', 'dancing,', 'and nobody', 'could explain why.', 'In July 1518,', 'something', 'unbelievable', 'happened in', 'Strasbourg,', 'a city in', 'modern-day France.', 'A woman', 'reportedly began', 'dancing', 'uncontrollably', 'in the street.', 'But within days,', 'more people', 'started joining her.', 'Soon,', 'dozens had joined,', 'and historical', 'accounts suggest', 'the number', 'eventually reached', 'hundreds.', 'The city authorities', 'were so confused', 'that they even', 'arranged places', 'and musicians', 'for the dancers.', 'But the strange', 'outbreak continued.', 'Some historians', 'believe', 'extreme stress,', 'combined with', 'religious fears', 'and difficult', 'living conditions,', 'may have', 'contributed.', 'By September,', 'the dancing outbreak', 'had finally faded.', "It's remembered as", 'the Dancing Plague', 'of 1518,', 'and centuries later,', 'nobody knows', 'exactly', 'what caused it.']
KEY = {3: {'dancing,', 'dancing', 'dancing.'}, 5: {'why.', 'why', 'why,'}, 6: {'1518', '1518.', '1518,'}, 8: {'unbelievable,', 'unbelievable', 'unbelievable.'}, 10: {'strasbourg,', 'strasbourg', 'strasbourg.'}, 12: {'france,', 'france', 'france.'}, 13: {'woman,', 'woman.', 'woman'}, 15: {'dancing,', 'dancing', 'dancing.'}, 16: {'uncontrollably,', 'uncontrollably.', 'uncontrollably'}, 18: {'days', 'days,', 'days.'}, 20: {'joining', 'joining.', 'joining,'}, 22: {'dozens', 'dozens.', 'dozens,'}, 27: {'hundreds,', 'hundreds.', 'hundreds'}, 29: {'confused', 'confused.', 'confused,'}, 32: {'musicians.', 'musicians', 'musicians,'}, 35: {'continued.', 'continued', 'continued,'}, 38: {'stress', 'stress.', 'stress,'}, 40: {'fears,', 'religious', 'religious.', 'fears', 'religious,', 'fears.'}, 42: {'conditions', 'conditions,', 'living.', 'living,', 'living', 'conditions.'}, 45: {'september,', 'september.', 'september'}, 47: {'faded', 'faded.', 'faded,'}, 49: {'dancing,', 'dancing', 'dancing.', 'plague', 'plague,', 'plague.'}, 50: {'1518', '1518.', '1518,'}, 52: {'nobody,', 'nobody.', 'nobody'}, 54: {'caused', 'caused.', 'caused,'}}
DUR = 50.4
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
