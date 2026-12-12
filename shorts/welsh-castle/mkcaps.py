# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['A man built', 'an entire castle', 'with his own two hands.', 'His name was', 'Mikey Allen,', 'and he had an', 'unusual dream,',
      'to build a real', 'stone castle', 'in the Welsh countryside.', 'Without a construction crew,', 'he spent years', 'collecting stones',
      'and carefully', 'putting them together.', 'Day after day,', 'he worked on his creation,', 'turning an empty', 'piece of land',
      'into something', 'that looked like a castle', 'straight out of', 'medieval times.', 'He carefully built', 'its walls,', 'added towers,',
      'and slowly', 'watched his dream', 'become reality.', 'But building', "a castle wasn't", 'as simple', 'as he expected.', 'His project',
      'attracted attention', 'from local authorities,', 'who raised concerns', 'about the construction.', 'What started', "as one man's dream",
      'had turned into', 'a major controversy.', 'And all of it', 'began because', 'one man wanted', 'to build his', 'very own castle.']
KEY = {1: {'entire', 'castle'}, 2: {'two', 'hands.'}, 4: {'mikey', 'allen,'}, 6: {'dream,'}, 8: {'stone', 'castle'}, 9: {'welsh'}, 10: {'crew,'},
       11: {'years'}, 12: {'stones'}, 15: {'day,'}, 16: {'creation,'}, 17: {'empty'}, 18: {'land'}, 20: {'castle'}, 22: {'medieval'},
       24: {'walls,'}, 25: {'towers,'}, 27: {'dream'}, 28: {'reality.'}, 29: {'but'}, 31: {'simple'}, 35: {'local', 'authorities,'},
       36: {'concerns'}, 37: {'construction.'}, 39: {'dream'}, 41: {'controversy.'}, 46: {'own', 'castle.'}}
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
x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(52.0 * 30)
rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
a = np.clip(rms / np.percentile(rms[rms > 0], 95), 0, 1); a[a < 0.08] = 0
a = np.convolve(a, [0.25, 0.5, 0.25], 'same')
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
