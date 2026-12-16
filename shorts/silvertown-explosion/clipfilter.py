# filters clipcheck output: drops a flag's own holder gripping its pole (crowd i holds FLAG i/3), which is intended contact
import re, sys
for line in open(sys.argv[1]):
    if '|' not in line: print(line.strip()); continue
    t, rest = line.split('|', 1); keep = []
    for h in rest.split(' ; '):
        h = h.strip(); m = re.match(r'crowd(\d+) vs FLAG(\d+) [\d.]+ \(\S+ x Cylinder', h)
        if m and int(m.group(1)) == 3 * int(m.group(2)): continue
        keep.append(h)
    if keep: print(t.strip(), '|', ' ; '.join(keep))
