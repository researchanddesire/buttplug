"""Remove tracks KiCad flags as dangling (from a DRC json), and vias with nothing attached."""
import sys, json, math; sys.path.insert(0,'build'); from sx import *
b,drc=sys.argv[1],sys.argv[2]; root=parse(open(b).read()); nn={n[1].raw:n[2].value for n in children(root,'net')}
d=json.load(open(drc)); flagged=[(i['description'],i['pos']) for v in d['violations'] if v['type']=='track_dangling' for i in v['items']]
drop=[]
for desc,pos in flagged:
    for it in root:
        if not (isinstance(it,list) and tag(it)=='segment'): continue
        if f"[{nn[child(it,'net')[1].raw]}]" not in desc or child(it,'layer')[1].value not in desc: continue
        a=child(it,'start'); e=child(it,'end')
        if any(abs(fnum(p[1])-pos['x'])<0.005 and abs(fnum(p[2])-pos['y'])<0.005 for p in (a,e)): drop.append(it)
ids=set(map(id,drop)); root[:]=[it for it in root if id(it) not in ids]
segs=[it for it in root if isinstance(it,list) and tag(it)=='segment']
dv=[]
for v in [it for it in root if isinstance(it,list) and tag(it)=='via']:
    n=child(v,'net')[1].raw
    if nn[n]=='GND': continue
    a=child(v,'at'); q=(fnum(a[1]),fnum(a[2])); r=fnum(child(v,'size')[1])/2
    if not any(child(s,'net')[1].raw==n and any(math.hypot(fnum(child(s,k)[1])-q[0],fnum(child(s,k)[2])-q[1])<=r+0.02 for k in ('start','end')) for s in segs): dv.append(v)
ids=set(map(id,dv)); root[:]=[it for it in root if id(it) not in ids]
open(b,'w').write(dump(root)+'\n'); print('dropped flagged tracks',len(drop),'orphan vias',len(dv))
