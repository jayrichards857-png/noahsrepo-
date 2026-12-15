# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
# The transcriber spelled the name 'Carl'; his name is Karl, so the captions say Karl.
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
# The opening line is a newer recording of the same voice that says 'not knowing' (he didn't know at the start how
# long it would take); narration.wav is that line spliced onto the original recording, which takes over at 5.36 s
# ('No planes' onward, at its original times). The opening words' timings come from the spliced file.
W[0:13] = [{'word': w['word'], 'start': w['start'], 'end': w['end']} for w in json.load(open('newvo/splice_tr.json'))['words'][:14]]
assert [w['word'] for w in W[:15]] == ['Imagine', 'leaving', 'your', 'home', 'one', 'day,', 'not', 'knowing', 'you', "won't", 'return', 'for', '28', 'years.', 'No'], [w['word'] for w in W[:15]]
for w in W:
    if w['word'].strip(',.') == 'Carl': w['word'] = w['word'].replace('Carl', 'Karl')
CH = ['Imagine leaving', 'your home one day,', "not knowing you won't return", 'for 28 years.', 'No planes,', 'no shortcuts,', 'just one man', 'trying to walk', 'across the entire world', 'to get back home.',
      'His name was', 'Karl Bushby,', 'and in 1998', 'he started his journey', 'at the southern tip', 'of Chile.', 'His goal?', 'Walk all the way', 'back to his home', 'in England', 'without using transportation', 'to move forward.',
      'But the journey became', 'almost impossible.', 'He crossed', 'dangerous jungles,', 'endless deserts,', 'and even the frozen', 'Bering Strait', 'between Alaska and Russia.', 'And when land routes', 'became impossible,', 'he did something', 'unbelievable.',
      'He swam across', 'the Caspian Sea', 'for 31 days.', 'Then, after nearly', 'three decades,', 'he faced one', 'final challenge,', 'swimming across', 'the English Channel.', 'On November 2nd, 2026,', 'Karl finally reached', "his mother's front door", 'in England.',
      'He had traveled around', '31,000 miles', 'across four continents,', 'all to complete', 'one journey', 'that took 28 years.', 'And just like that,', 'he was finally home.']
KEY = {3: {'28', 'years.'}, 4: {'planes,'}, 5: {'shortcuts,'}, 8: {'entire', 'world'}, 9: {'home.'}, 11: {'karl', 'bushby,'}, 12: {'1998'}, 15: {'chile.'}, 19: {'england'}, 20: {'transportation'},
       23: {'impossible.'}, 25: {'jungles,'}, 26: {'deserts,'}, 28: {'bering', 'strait'}, 31: {'impossible,'}, 33: {'unbelievable.'}, 35: {'caspian', 'sea'}, 36: {'31', 'days.'}, 38: {'three', 'decades,'},
       40: {'final'}, 42: {'english', 'channel.'}, 43: {'2026,'}, 45: {"mother's", 'front', 'door'}, 48: {'31,000', 'miles'}, 49: {'four', 'continents,'}, 52: {'28', 'years.'}, 54: {'home.'}}
DUR = 71.0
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
def env(f):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(pcm, np.float32); hop = 1600; n = int(DUR * 30)
    return np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(n)])
def mouth(rms, ref):
    a = np.clip(rms / np.percentile(ref[ref > 0], 95), 0, 1); a[a < 0.08] = 0
    return np.convolve(a, [0.25, 0.5, 0.25], 'same')
ref = env('narration.mp3')                          # the original recording sets the scale, so the rest is unchanged
a = mouth(ref, ref); S = int(5.36 * 30)            # the spliced opening line (0-5.36 s) from narration.wav
a[:S] = mouth(env('narration.wav'), ref)[:S]
json.dump([round(float(v), 3) for v in a], open('amp.json', 'w')); print('amp frames', len(a))
