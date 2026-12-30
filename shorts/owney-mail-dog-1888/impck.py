import re,sys,glob,os
def exports(f,seen=()):
    s=open(f).read(); E=set(re.findall(r'export\s+(?:async\s+)?(?:function\*?|class)\s+(\w+)',s))
    for m in re.finditer(r'export\s+(?:const|let|var)\s+(.*)',s):
        # names at bracket depth 0 followed by '='
        d=0; tok=''; line=m.group(1); st=True; q=None; i=0
        while i<len(line):
            c=line[i]
            if q:
                if c=='\\': i+=1
                elif c==q: q=None
            elif c in '\'"`': q=c
            elif c in '([{': d+=1
            elif c in ')]}': d-=1
            elif d==0 and c==',': st=True; tok=''; i+=1; continue
            elif d==0 and c==';': break
            if st and d==0 and not q:
                k=re.match(r'\s*(\w+)\s*(=(?!>)|,|;|$)',line[i:])
                if k: E.add(k.group(1)); st=False
                elif not c.isspace(): st=False
            i+=1
    for m in re.finditer(r'export\s*\{([^}]*)\}(?:\s*from\s*[\'"]\./([\w.]+)[\'"])?',s):
        for n in m.group(1).split(','):
            n=n.strip()
            if n: E.add(n.split(' as ')[-1].strip())
    for m in re.finditer(r'export\s*\*\s*from\s*[\'"]\./([\w.]+)[\'"]',s):
        if m.group(1) not in seen: E|=exports(m.group(1),seen+(f,))
    return E
bad=0
for f in sys.argv[1:]:
    s=open(f).read()
    for m in re.finditer(r'import\s*(?:\w+\s*,\s*)?\{([^}]*)\}\s*from\s*[\'"]\./([\w.]+)[\'"]',s):
        if not os.path.exists(m.group(2)): print(f,'missing file',m.group(2)); bad=1; continue
        E=exports(m.group(2)); 
        for n in m.group(1).split(','):
            n=n.strip().split(' as ')[0].strip()
            if n and n not in E: print(f,'<-',m.group(2),'has no',n, '| found in', [g for g in glob.glob('*.js') if g!='scene.js' and n in exports(g)][:5]); bad=1
sys.exit(bad)
