# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}   # '$5 million dollars' reads as '5 million dollars' on screen
DROP = set()
CH = ['Imagine going', 'to court', 'and suing yourself', 'for $5 million.', 'In 1995,', 'a prisoner named', 'Robert Lee Brock', 'actually tried it.', 'While sitting', 'inside a Virginia prison,', 'Brock filed', 'a lawsuit', 'against himself,', 'claiming he had', 'violated his own', 'civil rights.', 'His argument was', 'that his drinking', 'and criminal behavior', 'had helped land him', 'behind bars.', "But here's where", 'things got', 'even stranger.', 'Brock demanded', 'that the government', 'pay him', '$5 million dollars', "because he couldn't", 'work in prison', 'and earn money', 'to pay himself.', 'He even suggested', 'that he would', 'repay the government', 'after getting released.', 'But the judge', "wasn't convinced.", 'The court dismissed', 'his bizarre lawsuit,', 'ending his attempt', 'to collect', 'millions of dollars.', 'His argument', 'had turned an', 'ordinary lawsuit', 'into one of', 'the strangest legal', 'stories ever.', "That's right,", 'a man actually', 'tried to sue himself', 'for five million dollars', 'and make', 'the government', 'pay him instead.']
KEY = {1: {'court'}, 2: {'yourself', 'suing'}, 3: {'million.', '$5'}, 4: {'1995,'}, 6: {'lee', 'robert', 'brock'}, 7: {'tried'}, 9: {'prison,'}, 11: {'lawsuit'}, 12: {'himself,'}, 14: {'own'}, 15: {'civil', 'rights.'}, 17: {'drinking'}, 18: {'criminal'}, 20: {'bars.'}, 23: {'stranger.'}, 25: {'government'}, 27: {'million', '$5'}, 28: {"couldn't"}, 29: {'work'}, 31: {'himself.'}, 34: {'repay'}, 35: {'released.'}, 36: {'judge'}, 37: {"wasn't"}, 38: {'dismissed'}, 39: {'bizarre'}, 42: {'millions'}, 45: {'ordinary'}, 47: {'strangest'}, 51: {'himself'}, 52: {'million', 'five'}, 54: {'government'}, 55: {'instead.'}}
DUR = 57.4
caps, i = [], 0
for ci, text in enumerate(CH):
    toks = text.split(); ws = W[i:i + len(toks)]; i += len(toks)
    assert [re.sub(r'\W', '', a).lower() for a in toks] == [re.sub(r'\W', '', w['word']).lower() for w in ws], (text, [w['word'] for w in ws])
    words = []
    for w in ws:
        if w['word'].lower() in DROP: words[-1]['e'] = round(w['end'], 2); continue
        s = round(w['start'], 2)
        if words and s < words[-1]['s']: s = words[-1]['s']
        words.append({'w': '5' if text.startswith('$5') and w['word'] == '$5' else SPELL.get(w['word'].lower(), w['word']), 's': s, 'e': round(w['end'], 2), 'k': w['word'].lower() in KEY.get(ci, set())})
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
