# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['In 1917,', 'a massive explosion', 'ripped through London,', 'making people believe', 'the Germans were attacking.', "But it wasn't", 'an air raid.', 'It was a factory.',
      'In East London,', 'workers were producing', 'explosives for World War I.', 'Then, a fire broke out,', 'and moments later,', 'around 50 tons', 'of TNT exploded.',
      'The blast destroyed', 'nearby buildings,', 'shattered windows,', 'and shook neighborhoods', 'across London.', 'The explosion killed', '73 people', 'and injured', 'more than 400.',
      'But what made this', 'disaster even worse?', 'Warnings had been raised', "about the factory's", 'dangerous location,', 'but it continued', 'producing explosives.',
      'It became known as', 'the Silvertown Explosion,', "one of Britain's worst", 'industrial disasters.']
KEY = {0: {'1917,'}, 1: {'explosion'}, 2: {'london,'}, 4: {'germans'}, 6: {'air', 'raid.'}, 7: {'factory.'}, 8: {'east'}, 10: {'explosives'}, 11: {'fire'}, 13: {'50', 'tons'}, 14: {'tnt', 'exploded.'},
       15: {'destroyed'}, 17: {'shattered'}, 18: {'shook'}, 20: {'killed'}, 21: {'73'}, 23: {'400.'}, 25: {'worse?'}, 26: {'warnings'}, 28: {'dangerous'}, 29: {'continued'}, 32: {'silvertown', 'explosion,'},
       33: {'worst'}, 34: {'disasters.'}}
DUR = 47.0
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
