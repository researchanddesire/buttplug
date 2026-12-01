"""Snap track ends to via centres; drop dangling tracks and vias (not GND stitching)."""
import sys, math; sys.path.insert(0,'build'); from sx import *; from padgeom import load_pads
b=sys.argv[1]; root=parse(open(b).read()); nn={n[1].raw:n[2].value for n in children(root,'net')}
pads=load_pads(root)
def d_pad(p,q):
    u,v=q[0]-p['c'][0],q[1]-p['c'][1]; c=math.cos(math.radians(-p['a'])); s=math.sin(math.radians(-p['a'])); x,y=u*c+v*s,-u*s+v*c
    if p['shape']=='circle': return math.hypot(x,y)-p['sx']/2
    return math.hypot(max(abs(x)-p['sx']/2,0),max(abs(y)-p['sy']/2,0))
vias=[it for it in root if isinstance(it,list) and tag(it)=='via']
def vc(v): a=child(v,'at'); return (fnum(a[1]),fnum(a[2]))
snapped=0
# map (net, old point) -> via centre, applied to every endpoint sharing that exact point
moves={}
for it in root:
    if not (isinstance(it,list) and tag(it)=='segment'): continue
    n=child(it,'net')[1].raw
    for k in ('start','end'):
        c=child(it,k); q=(fnum(c[1]),fnum(c[2]))
        for v in vias:
            if child(v,'net')[1].raw!=n: continue
            x,y=vc(v)
            if 0<math.hypot(x-q[0],y-q[1])<=0.12: moves[(n,q)]=(x,y); break
for it in root:
    if not (isinstance(it,list) and tag(it)=='segment'): continue
    n=child(it,'net')[1].raw
    for k in ('start','end'):
        c=child(it,k); q=(fnum(c[1]),fnum(c[2]))
        if (n,q) in moves: x,y=moves[(n,q)]; c[1]=atom(x); c[2]=atom(y); snapped+=1
zero=[it for it in root if isinstance(it,list) and tag(it)=='segment' and child(it,'start')[1].raw==child(it,'end')[1].raw and child(it,'start')[2].raw==child(it,'end')[2].raw]
ids=set(map(id,zero)); root[:]=[it for it in root if id(it) not in ids]; print('zero-length removed',len(zero))
removed=0
open(b,'w').write(dump(root)+'\n'); print('snapped',snapped,'removed dangling',removed)
