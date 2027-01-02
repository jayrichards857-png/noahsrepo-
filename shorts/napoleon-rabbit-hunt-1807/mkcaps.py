# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['Napoleon Bonaparte', 'once planned', 'a rabbit hunt,', 'but instead of', 'hunting rabbits,', 'he ended up', 'being chased', 'by hundreds of them.', 'The strange incident', 'reportedly happened', "when Napoleon's", 'chief of staff,', 'Alexandre Berthier,', 'organized', 'a hunting trip.', 'Hundreds of rabbits', 'were gathered', 'for the occasion,', 'and everything', 'seemed ready.', 'But there was', 'one major mistake.', 'The rabbits were', 'domesticated,', 'not wild.', 'When their cages', 'were opened,', 'the rabbits', "didn't run away.", 'Instead,', 'they rushed straight', 'toward Napoleon', 'and his companions.', 'At first,', 'everyone was confused.', 'But soon,', 'the rabbits were', 'surrounding', 'the hunting party,', 'jumping toward', 'their legs', 'and refusing', 'to back away.', "Napoleon's men", 'tried to scare', 'them off,', 'but the animals', 'kept coming.', 'Eventually,', 'Napoleon and', 'his companions', 'had to retreat', 'to their carriages.', 'Think about that.', 'The man who', 'conquered', 'enormous parts', 'of Europe', 'was reportedly', 'forced to retreat', 'from a group of', 'hungry rabbits.', 'No enemy army,', 'no battlefield,', 'just hundreds', 'of rabbits', 'chasing down', "one of history's", 'most famous', 'military commanders.']
KEY = {0: {'napoleon', 'bonaparte'}, 2: {'hunt,', 'rabbit'}, 6: {'chased'}, 7: {'hundreds'}, 8: {'strange'}, 12: {'alexandre', 'berthier,'}, 14: {'hunting', 'trip.'}, 15: {'hundreds'}, 19: {'ready.'}, 21: {'mistake.', 'major'}, 23: {'domesticated,'}, 24: {'wild.'}, 26: {'opened,'}, 28: {"didn't"}, 30: {'straight'}, 31: {'napoleon'}, 34: {'confused.'}, 37: {'surrounding'}, 40: {'legs'}, 41: {'refusing'}, 44: {'scare'}, 47: {'coming.'}, 51: {'retreat'}, 52: {'carriages.'}, 53: {'think'}, 55: {'conquered'}, 57: {'europe'}, 59: {'retreat'}, 61: {'hungry', 'rabbits.'}, 62: {'army,'}, 63: {'battlefield,'}, 64: {'hundreds'}, 66: {'chasing'}, 68: {'famous'}, 69: {'commanders.'}}
DUR = 65.4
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
