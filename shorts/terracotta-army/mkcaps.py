# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['In 1974,', 'a group of farmers', 'digging a well', 'in China', 'accidentally uncovered', 'something unbelievable.',
      'Beneath the ground,', 'they found pieces', 'of a life-sized', 'clay soldier.', 'But they had no idea', 'what they had just discovered,',
      'or that thousands more', 'were waiting', 'beneath the earth.', 'As archaeologists', 'began digging,', 'they uncovered thousands',
      'of terracotta warriors', 'arranged in massive', 'underground formations.', 'Each soldier had', 'unique facial features,', 'hairstyles,',
      'and armor.', 'The army was built', 'over 2,000 years ago', 'to protect the tomb', "of China's first emperor,", 'Qin Shi Huang.',
      'And for centuries,', 'this enormous army', 'had remained buried,', 'waiting to be discovered.']
KEY = {0: {'1974,'}, 1: {'farmers'}, 2: {'well'}, 3: {'china'}, 4: {'accidentally'}, 5: {'unbelievable.'}, 6: {'ground,'}, 7: {'pieces'},
       8: {'life-sized'}, 9: {'clay', 'soldier.'}, 10: {'idea'}, 11: {'discovered,'}, 12: {'thousands'}, 13: {'waiting'}, 14: {'earth.'},
       15: {'archaeologists'}, 16: {'digging,'}, 17: {'thousands'}, 18: {'terracotta', 'warriors'}, 19: {'massive'}, 20: {'formations.'},
       22: {'unique'}, 23: {'hairstyles,'}, 24: {'armor.'}, 25: {'built'}, 26: {'2,000'}, 27: {'tomb'}, 28: {'first', 'emperor,'},
       29: {'qin', 'shi', 'huang.'}, 30: {'centuries,'}, 31: {'enormous'}, 32: {'buried,'}, 33: {'discovered.'}}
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
x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(44.6 * 30)
rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
a = np.clip(rms / np.percentile(rms[rms > 0], 95), 0, 1); a[a < 0.08] = 0
a = np.convolve(a, [0.25, 0.5, 0.25], 'same')
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
