import json,glob
s=open('cull.js').read(); B=json.loads(s[s.index('{'):s.rindex('}')+1]); B={k:set(map(int,v)) for k,v in B.items()}
for f in glob.glob('cull.*.json'):
    for k,v in json.load(open(f)).items(): B.setdefault(k,set()).update(map(int,v))
open('cull.js','w').write('export const BAD = '+json.dumps({k:sorted(v) for k,v in B.items()},separators=(',',':'))+';\n'); print({k:len(v) for k,v in B.items()})
