# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['Imagine sending', 'a letter', 'and having it arrive', 'more than', 'a century later.', 'In 1916,', 'during', 'World War I,', 'a letter was sent', 'from Bath, England', 'to an address', 'in London,', 'but somehow', 'it never reached', 'its destination.', 'More than', '100 years passed', 'and the letter', 'remained missing.', 'Then, in 2021,', 'it suddenly appeared', 'in a mailbox', 'in Crystal Palace,', 'London.', 'The envelope', 'still had its', 'original stamp,', 'featuring', 'King George V.', 'The letter', 'was addressed to', 'a woman named', 'Katie Marsh', 'and had been sent', 'by her friend', 'Christabel Mennell.', 'But there was', 'one problem.', 'Katie had been', 'gone for decades', 'and the people living', 'at the address', 'had no idea why', 'the letter had taken', 'so long.', "Even Royal Mail", "couldn't explain", 'what had happened.', 'A message written', 'during World War I', 'had finally arrived', 'in the modern world,', '107 years', 'too late.']
KEY = {1: {'letter'}, 4: {'century', 'later.'}, 5: {'1916,'}, 7: {'war', 'world', 'i,'}, 9: {'bath,'}, 11: {'london,'}, 13: {'never'}, 16: {'100', 'years'}, 18: {'missing.'}, 19: {'2021,'}, 20: {'appeared'}, 21: {'mailbox'}, 22: {'crystal', 'palace,'}, 26: {'original', 'stamp,'}, 28: {'king', 'george', 'v.'}, 32: {'katie', 'marsh'}, 35: {'christabel', 'mennell.'}, 37: {'problem.'}, 39: {'gone', 'decades'}, 42: {'no', 'idea'}, 44: {'long.'}, 45: {'royal', 'mail'}, 46: {"couldn't"}, 49: {'war', 'world', 'i'}, 50: {'finally', 'arrived'}, 51: {'modern'}, 52: {'107', 'years'}, 53: {'late.'}}
DUR = 53.6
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
