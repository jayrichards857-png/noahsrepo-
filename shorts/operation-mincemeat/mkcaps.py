# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['The Allies had', 'a secret plan,', 'and it depended', 'on a dead man.', 'In 1943,', 'British intelligence', 'created one', 'of the strangest', 'deceptions', 'of World War II.',
      'They gave', 'a deceased man', 'a fake identity,', 'calling him', 'Major William Martin.', 'Then, they placed', 'false military documents', 'with him,',
      'suggesting the Allies', 'planned to invade', 'Greece', 'instead of Sicily.', 'His body', 'was discovered', 'off the coast of Spain,', 'and the documents',
      'eventually reached', 'German intelligence.', 'The Nazis believed', 'the deception', 'and shifted attention', 'toward other locations.', 'Meanwhile,',
      'Allied forces', 'invaded Sicily.', 'One carefully', 'planned deception', 'had helped change', 'the course of the war.']
KEY = {1: {'secret'}, 3: {'dead', 'man.'}, 4: {'1943,'}, 5: {'intelligence'}, 7: {'strangest'}, 8: {'deceptions'}, 9: {'world', 'war', 'ii.'}, 11: {'deceased'},
       12: {'fake', 'identity,'}, 14: {'major', 'william', 'martin.'}, 16: {'false'}, 20: {'greece'}, 21: {'sicily.'}, 23: {'discovered'}, 24: {'spain,'},
       25: {'documents'}, 27: {'german'}, 28: {'believed'}, 29: {'deception'}, 30: {'shifted'}, 33: {'allied'}, 34: {'sicily.'}, 36: {'deception'}, 37: {'change'}, 38: {'war.'}}
caps, i = [], 0
for ci, text in enumerate(CH):
    toks = text.split(); ws = W[i:i + len(toks)]; i += len(toks)
    assert [re.sub(r'\W', '', a).lower() for a in toks] == [re.sub(r'\W', '', w['word']).lower() for w in ws], (text, [w['word'] for w in ws])
    words = [{'w': w['word'], 's': round(w['start'], 2), 'e': round(w['end'], 2), 'k': w['word'].lower() in KEY.get(ci, set())} for w in ws]
    caps.append({'words': words, 's': round(max(0, ws[0]['start'] - 0.12), 2), 'end_w': ws[-1]['end']})
assert i == len(W)
for k, c in enumerate(caps):
    nxt = caps[k + 1]['s'] if k + 1 < len(caps) else 1e9
    c['e'] = round(nxt if nxt - c['end_w'] < 0.6 else c['end_w'] + 0.16, 2); del c['end_w']
json.dump(caps, open('captions.json', 'w'))
print(len(caps), 'caption chunks; last ends', caps[-1]['e'])
# mouth amplitude
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'narration.mp3', '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(43.0 * 30)
rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
a = np.clip(rms / np.percentile(rms[rms > 0], 95), 0, 1); a[a < 0.08] = 0
a = np.convolve(a, [0.25, 0.5, 0.25], 'same')
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
