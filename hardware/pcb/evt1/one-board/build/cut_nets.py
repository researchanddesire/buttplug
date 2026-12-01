"""Re-pose footprints after routing: delete the copper of their small nets, cut big-net stubs at their old pads, then move them.
usage: cut_nets.py board.kicad_pcb REF [REF...]   (new poses come from build/plan.py)"""
import sys, math
sys.path.insert(0,'build'); sys.path.insert(0,'.')
from sx import *; from padgeom import load_pads; import plan
from compact_layout import set_pose
BIG={'GND','3V3','SYS','PACK_P','MOTOR_3V7','VBUS_CHG'}
board=sys.argv[1]; refs=sys.argv[2:]
root=parse(open(board).read()); netname={n[1].raw:n[2].value for n in children(root,'net')}
pads=[p for p in load_pads(root) if p['ref'] in refs and p['net']]
small=set(p['net'] for p in pads if p['net'] not in BIG and not p['net'].startswith('unconnected'))
def touches(seg,p):
    for q in (seg['a'],seg['b']):
        u,v=q[0]-p['c'][0],q[1]-p['c'][1]
        c=math.cos(math.radians(-p['a'])); s=math.sin(math.radians(-p['a'])); x,y=u*c+v*s,-u*s+v*c
        if abs(x)<=p['sx']/2+0.05 and abs(y)<=p['sy']/2+0.05: return True
    return False
keep=[]; cut=0
for it in root:
    if isinstance(it,list) and tag(it) in ('segment','via','arc'):
        n=netname[child(it,'net')[1].raw]
        if n in small: cut+=1; continue
        if tag(it)=='segment':
            s=child(it,'start'); e=child(it,'end'); seg=dict(a=(fnum(s[1]),fnum(s[2])),b=(fnum(e[1]),fnum(e[2])))
            if any(p['net']==n and touches(seg,p) for p in pads): cut+=1; continue
    keep.append(it)
root[:]=keep
for fp in children(root,'footprint'):
    r=ref_of(fp)
    if r in refs:
        x,y,rot,side=plan.P[r]; set_pose(fp,x,y,float(rot),side)
# copper of other nets colliding with the moved pads at their new places
newpads=[p for p in load_pads(root) if p['ref'] in refs]
def d_pad(p,q):
    u,v=q[0]-p['c'][0],q[1]-p['c'][1]
    c=math.cos(math.radians(-p['a'])); s=math.sin(math.radians(-p['a'])); x,y=u*c+v*s,-u*s+v*c
    if p['shape']=='circle': return math.hypot(x,y)-p['sx']/2
    return math.hypot(max(abs(x)-p['sx']/2,0),max(abs(y)-p['sy']/2,0))
def d_seg(a,b,q):
    ax,ay=a; bx,by=b; qx,qy=q; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((qx-ax)*dx+(qy-ay)*dy)/L2)); return math.hypot(qx-(ax+t*dx),qy-(ay+t*dy))
keep=[]; col=0
for it in root:
    if isinstance(it,list) and tag(it) in ('segment','via'):
        n=netname[child(it,'net')[1].raw]; hit=False
        if tag(it)=='via':
            a=child(it,'at'); q=(fnum(a[1]),fnum(a[2])); r=fnum(child(it,'size')[1])/2
            hit=any(p['net']!=n and d_pad(p,q)<r+0.2 for p in newpads)
        else:
            s=child(it,'start'); e=child(it,'end'); a=(fnum(s[1]),fnum(s[2])); b=(fnum(e[1]),fnum(e[2])); w=fnum(child(it,'width')[1]); L=child(it,'layer')[1].value
            for p in newpads:
                if p['net']==n or L not in p['layers']: continue
                # sample along the segment
                m=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/0.1)+1)
                if any(d_pad(p,(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m))<w/2+0.17 for i in range(m+1)): hit=True; break
        if hit: col+=1; continue
    keep.append(it)
root[:]=keep
open(board,'w').write(dump(root)+'\n')
print('cut',cut,'copper items; nets cleared:',sorted(small),'; moved',refs,'; colliding copper removed',col)
