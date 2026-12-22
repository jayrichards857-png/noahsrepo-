# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['In 1647,', 'celebrating Christmas', 'in England was', 'actually against', 'the law.', 'But who decided', 'to ban it?', "It wasn't a king.", "It was England's", 'Puritan-controlled', 'Parliament.', 'They believed', 'Christmas celebrations', 'had become', 'too focused on', 'drinking,', 'feasting,', 'and partying', 'instead of religion.', 'So Parliament banned', 'Christmas festivities', 'and ordered shops', 'to stay open on', 'December 25th.', 'But people', "weren't happy.", 'Across England,', 'people protested', 'and continued', 'celebrating despite', 'the restrictions.', 'The ban continued', 'for years', 'until 1660,', 'when King Charles II', 'returned to the throne', 'and Christmas celebrations', 'were restored.', 'And the man', 'everyone blames,', 'Oliver Cromwell?', "But he didn't", 'actually introduce', 'the ban.']
KEY = {0: {'1647,'}, 1: {'christmas'}, 3: {'against'}, 4: {'law.'}, 6: {'ban'}, 7: {'king.'}, 9: {'puritan-controlled'}, 10: {'parliament.'}, 12: {'christmas'}, 15: {'drinking,'}, 16: {'feasting,'}, 17: {'partying'}, 18: {'religion.'}, 19: {'banned'}, 21: {'shops'}, 22: {'open'}, 23: {'december', '25th.'}, 25: {"weren't", 'happy.'}, 27: {'protested'}, 29: {'celebrating'}, 31: {'ban'}, 32: {'years'}, 33: {'1660,'}, 34: {'charles', 'ii'}, 36: {'christmas'}, 37: {'restored.'}, 39: {'blames,'}, 40: {'oliver', 'cromwell?'}, 41: {"didn't"}, 43: {'ban.'}}
DUR = 48.0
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
