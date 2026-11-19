import sys, json, math
sys.path.insert(0,'.'); sys.argv=[sys.argv[0],'.']+sys.argv[1:]
import gaps
f, names = sys.argv[2], sys.argv[3:]
d=json.load(open(f))['icons']
for nm in names:
    subs=gaps.subpaths(d[nm][2])
    for a in range(len(subs)):
        for b in range(a+1,len(subs)):
            m=gaps.min_dist(subs[a],subs[b])
            if .15<m<2.4:
                best=min(((math.dist(p,q),p,q) for p in subs[a] for q in subs[b]))
                print(nm, round(m,2), [round(v,2) for v in best[1]], [round(v,2) for v in best[2]])
