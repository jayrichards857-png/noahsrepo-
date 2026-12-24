# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
CH = ["Two of the world's", 'biggest tech companies', 'went to war', 'over the design', 'of a phone.', 'In 2011,', 'Apple sued Samsung,', 'claiming its smartphones', 'copied patented', 'iPhone designs', 'and features.', 'But Samsung', 'fought back,', 'arguing that Apple', 'had also violated', 'its patents.', 'In 2012,', 'a jury initially', 'ordered Samsung', 'to pay Apple', 'more than $1 billion.', 'But the battle', "wasn't over.", 'The case went', 'all the way to the', 'United States', 'Supreme Court,', 'which changed', 'how certain', 'design patent damages', 'could be calculated.', 'In 2018,', 'another jury', 'awarded Apple', 'roughly $539 million.', 'After years of', 'legal battles,', 'the companies', 'finally settled', 'their remaining', 'disputes.', 'All over the design', 'of a smartphone.']
KEY = {1: {'tech'}, 2: {'war'}, 3: {'design'}, 4: {'phone.'}, 5: {'2011,'}, 6: {'sued'}, 8: {'copied'}, 9: {'designs'}, 12: {'fought'}, 14: {'violated'}, 15: {'patents.'}, 16: {'2012,'}, 17: {'jury'}, 18: {'ordered'}, 20: {'billion.', '$1'}, 22: {"wasn't"}, 26: {'supreme', 'court,'}, 27: {'changed'}, 29: {'damages'}, 31: {'2018,'}, 32: {'jury'}, 34: {'million.', '$539'}, 35: {'years'}, 38: {'settled'}, 41: {'design'}, 42: {'smartphone.'}}
DUR = 48.4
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
