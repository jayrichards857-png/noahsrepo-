# captions.json (chunked words with keyword flags) and amp.json (mouth openness per frame) from the narration
import json, re, subprocess, numpy as np
W = json.load(open('transcript.json'))['words']
CH = ['Imagine walking', 'down the street', 'when suddenly', 'a giant wave', 'of molasses', 'comes rushing', 'toward you.', 'This actually happened', 'in Boston,', 'and the disaster', 'changed the city', 'forever.', 'On January 15th,', '1919,', 'a massive', 'storage tank', 'holding millions', 'of gallons', 'of molasses', 'suddenly burst.', 'A huge wave', 'of sticky molasses', 'rushed through', 'the streets,', 'knocking buildings', 'off their foundations', 'and sweeping away', 'everything in its path.', 'People were trapped,', 'horses struggled', 'to escape,', 'and rescue crews', 'had trouble moving', 'through the thick mess.', "But here's", 'what made it', 'even worse.', 'The disaster', 'could have been', 'prevented.', 'The tank', 'had shown signs', 'of leaking,', 'but serious problems', 'with its construction', 'and safety', 'had not been', 'properly addressed.', 'The cleanup', 'took weeks,', 'and the neighborhood', 'was left', 'badly damaged.', 'Today,', "it's remembered as", 'the Great', 'Molasses Flood', 'of Boston.']
KEY = {2: {'suddenly'}, 3: {'wave', 'giant'}, 4: {'molasses'}, 5: {'rushing'}, 6: {'you.'}, 7: {'actually'}, 8: {'boston,'}, 9: {'disaster'}, 11: {'forever.'}, 12: {'15th,', 'january'}, 13: {'1919,'}, 14: {'massive'}, 15: {'tank'}, 16: {'millions'}, 18: {'molasses'}, 19: {'burst.'}, 20: {'wave', 'huge'}, 21: {'sticky'}, 24: {'buildings'}, 25: {'foundations'}, 26: {'sweeping'}, 27: {'everything'}, 28: {'trapped,'}, 29: {'horses'}, 30: {'escape,'}, 31: {'rescue'}, 32: {'trouble'}, 33: {'thick'}, 36: {'worse.'}, 39: {'prevented.'}, 42: {'leaking,'}, 43: {'serious'}, 44: {'construction'}, 45: {'safety'}, 46: {'not'}, 48: {'cleanup'}, 49: {'weeks,'}, 52: {'damaged.'}, 54: {'remembered'}, 55: {'great'}, 56: {'molasses', 'flood'}, 57: {'boston.'}}
DUR = 50.6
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
