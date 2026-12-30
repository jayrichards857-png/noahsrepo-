# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
SPELL = {}
DROP = set()
CH = ['A stray dog', 'once became', 'one of the most', 'famous travelers', 'in the world,', 'without ever', 'buying a ticket.', 'His name was', 'Owney,', 'and his story', 'began in 1888,', 'when he wandered', 'into a post office', 'in Albany, New York.', 'The workers', 'let him stay,', 'and Owney quickly', 'became obsessed', 'with the mailbags.', 'He started', 'following them', 'onto railway', 'mail trains,', 'traveling across', 'America with', 'postal workers.', 'But his adventures', "didn't stop there.", 'In 1895,', 'Owney boarded', 'a steamship', 'and began an', 'incredible journey', 'around the world.', 'He visited places', 'including', 'Japan,', 'China,', 'Singapore,', 'and Egypt.', 'As he traveled,', 'postal workers', 'from different places', 'attached medals', 'and baggage tags', 'to his collar', 'as souvenirs.', 'Eventually,', 'he collected', 'so many', 'that postal officials', 'gave him a', 'special harness', 'to carry them.', 'Owney became', 'a legendary mascot', 'of the Railway', 'Mail Service.', 'Today,', 'his preserved body', 'and many of his tags', 'are displayed at', "the Smithsonian's", 'National Postal', 'Museum.']
KEY = {0: {'dog', 'stray'}, 3: {'travelers', 'famous'}, 6: {'ticket.'}, 8: {'owney,'}, 10: {'1888,'}, 13: {'albany,'}, 15: {'stay,'}, 17: {'obsessed'}, 18: {'mailbags.'}, 22: {'trains,', 'mail'}, 24: {'america'}, 27: {'stop'}, 28: {'1895,'}, 30: {'steamship'}, 33: {'world.'}, 36: {'japan,'}, 37: {'china,'}, 38: {'singapore,'}, 39: {'egypt.'}, 43: {'medals'}, 44: {'tags'}, 46: {'souvenirs.'}, 49: {'many'}, 52: {'harness'}, 55: {'mascot', 'legendary'}, 57: {'service.', 'mail'}, 59: {'preserved'}, 63: {'postal'}, 64: {'museum.'}}
DUR = 61.2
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
