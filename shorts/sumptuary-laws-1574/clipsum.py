import re,collections,sys
agg=collections.OrderedDict()
for f in sys.argv[1:]:
    for line in open(f):
        if '|' not in line:
            if 'ERR' in line: print(line.strip())
            continue
        t,rest=line.split('|',1); t=float(t)
        for h in rest.split(' ; '):
            m=re.match(r'\s*(\S+) vs (\S+) ([\d.]+) \((.*)\)',h)
            if not m: continue
            a,b,pen,lab=m.groups(); bb=re.sub(r'#\d+','',b)
            e=agg.setdefault((a,bb),[t,t,0,'',0]); e[1]=t; e[4]+=1
            if float(pen)>e[2]: e[2]=float(pen); e[3]=lab
for k,v in agg.items(): print(f"{v[0]:6.2f}-{v[1]:6.2f} n={v[4]:3d} {k[0]} vs {k[1][:50]} max={v[2]:.3f} {v[3][:130]}")
