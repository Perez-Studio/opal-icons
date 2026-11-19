import json, sys
src, outdir = sys.argv[1], sys.argv[2]
d=json.load(open(src))['icons']; items=list(d.items())
def ic(f,s,x,y,size,w):
    k=size/24
    return (f'<g transform="translate({x},{y}) scale({k})"><path d="{f}" fill="#000" fill-opacity=".12"/>'
            f'<path d="{s}" fill="none" stroke="#000" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/></g>')
for sh in range((len(items)+24)//25):
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1200" viewBox="0 0 1200 1200"><rect width="1200" height="1200" fill="#fff"/>']
    for i,(k,v) in enumerate(items[sh*25:sh*25+25]):
        cx,cy=(i%5)*240,(i//5)*240
        out.append(f'<rect x="{cx+4}" y="{cy+4}" width="232" height="232" fill="none" stroke="#ddd"/>')
        out.append(ic(v[1],v[2],cx+20,cy+14,132,1.6)+ic(v[1],v[2],cx+170,cy+30,40,2.0)+ic(v[1],v[2],cx+182,cy+100,16,1.3))
        out.append(f'<text x="{cx+120}" y="{cy+222}" font-family="Helvetica" font-size="17" text-anchor="middle">{k}</text>')
    out.append('</svg>'); open(f'{outdir}/s{sh}.svg','w').write(''.join(out))
