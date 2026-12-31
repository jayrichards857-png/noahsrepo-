# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['During World War II,', 'the American military', 'created an entire army', 'designed to', 'fool the enemy.', 'It was called', 'the Ghost Army.', 'Activated in 1944,', 'this secret unit', 'had around', '1,100 soldiers,', 'including artists,', 'actors,', 'and sound technicians.', 'But instead of', 'relying on traditional', 'military strength,', 'they used', 'inflatable tanks,', 'fake vehicles,', 'and recordings of', 'massive armies', 'moving across', 'the battlefield.', 'They even created', 'fake radio messages', 'to make imaginary', 'military units', 'seem real.', 'Their mission was', 'to convince', 'German forces', 'that thousands of', 'additional American', 'soldiers were nearby.', 'The Ghost Army', 'carried out', 'more than 20', 'deception operations', 'across Europe.', "And here's", 'the crazy part.', 'Their work remained', 'classified', 'for decades,', 'and their story', "wasn't widely", 'revealed until 1996.', "They weren't", 'an ordinary army.', 'They were', 'masters of deception.']
KEY = {0: {'ii,'}, 2: {'army', 'entire'}, 4: {'enemy.', 'fool'}, 6: {'ghost', 'army.'}, 7: {'1944,'}, 8: {'secret'}, 10: {'1,100'}, 11: {'artists,'}, 12: {'actors,'}, 13: {'sound'}, 16: {'strength,'}, 18: {'tanks,', 'inflatable'}, 19: {'vehicles,', 'fake'}, 21: {'armies', 'massive'}, 25: {'radio', 'fake'}, 26: {'imaginary'}, 28: {'real.'}, 31: {'german'}, 32: {'thousands'}, 34: {'nearby.'}, 37: {'20'}, 38: {'deception'}, 39: {'europe.'}, 41: {'crazy'}, 43: {'classified'}, 44: {'decades,'}, 47: {'1996.'}, 49: {'ordinary'}, 51: {'masters', 'deception.'}}
DUR = 51.6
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
