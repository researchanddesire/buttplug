"""Add a GND via (and a short stub) next to every GND SMD pad that lacks one, clear of all other copper."""
import sys, math, uuid, re
sys.path.insert(0,'build'); from sx import *
GND='GND'; VIA_D=0.45; VIA_R=VIA_D/2; CLR=0.11; STUB_W=0.2
BOARD=(74.0,90.0,126.0,110.0); CORNER_R=2.0; EDGE=0.3
board_path=sys.argv[1]; GRID=(len(sys.argv)>2 and sys.argv[2]=='grid'); max_r=1.6 if GRID else (float(sys.argv[2]) if len(sys.argv)>2 else 1.6)
root=parse(open(board_path).read())
netname={n[1].raw:n[2].value for n in children(root,'net')}
def rot(x,y,t):
    c=math.cos(math.radians(t)); s=math.sin(math.radians(t)); return (x*c+y*s,-x*s+y*c)
from padgeom import load_pads
pads=load_pads(root)
segs=[]; vias=[]
for it in root:
    if not isinstance(it,list): continue
    t=tag(it)
    if t=='segment':
        s=child(it,'start'); e=child(it,'end'); segs.append(dict(a=(fnum(s[1]),fnum(s[2])),b=(fnum(e[1]),fnum(e[2])),w=fnum(child(it,'width')[1]),layer=child(it,'layer')[1].value,net=netname[child(it,'net')[1].raw]))
    elif t=='via':
        a=child(it,'at'); vias.append(dict(c=(fnum(a[1]),fnum(a[2])),r=fnum(child(it,'size')[1])/2,net=netname[child(it,'net')[1].raw]))
keep=[]  # rectangles where vias are not allowed
for z in children(root,'zone'):
    ko=child(z,'keepout')
    if not ko: continue
    if child(ko,'vias')[1].value!='not_allowed': continue
    pts=[(fnum(p[1]),fnum(p[2])) for p in children(child(child(z,'polygon'),'pts'),'xy')]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; keep.append((min(xs),min(ys),max(xs),max(ys)))
def d_pad(p,q):
    u,v=rot(q[0]-p['c'][0],q[1]-p['c'][1],-p['a'])
    if p['shape']=='circle': return math.hypot(u,v)-p['sx']/2
    dx=max(abs(u)-p['sx']/2,0); dy=max(abs(v)-p['sy']/2,0); return math.hypot(dx,dy)
def d_seg(s,q):
    ax,ay=s['a']; bx,by=s['b']; qx,qy=q; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((qx-ax)*dx+(qy-ay)*dy)/L2))
    return math.hypot(qx-(ax+t*dx),qy-(ay+t*dy))-s['w']/2
def in_board(q,margin):
    x,y=q; X0,Y0,X1,Y1=BOARD
    if x<X0+margin or x>X1-margin or y<Y0+margin or y>Y1-margin: return False
    for cx,cy in ((X0+CORNER_R,Y0+CORNER_R),(X1-CORNER_R,Y0+CORNER_R),(X0+CORNER_R,Y1-CORNER_R),(X1-CORNER_R,Y1-CORNER_R)):
        if abs(x-cx)<CORNER_R and abs(y-cy)<CORNER_R and (x-cx)*(cx-(X0+X1)/2)>0 and (y-cy)*(cy-(Y0+Y1)/2)>0:
            if math.hypot(x-cx,y-cy)>CORNER_R-margin: return False
    return True
def near(items,q,r,key='c'):
    out=[]
    for it in items:
        if key=='seg':
            if min(it['a'][0],it['b'][0])-r>q[0] or max(it['a'][0],it['b'][0])+r<q[0] or min(it['a'][1],it['b'][1])-r>q[1] or max(it['a'][1],it['b'][1])+r<q[1]: continue
        else:
            if abs(it['c'][0]-q[0])>r or abs(it['c'][1]-q[1])>r: continue
        out.append(it)
    return out
def via_ok(q,target):
    if not in_board(q,EDGE+VIA_R+0.05): return False
    for k in keep:
        if k[0]-VIA_R<q[0]<k[2]+VIA_R and k[1]-VIA_R<q[1]<k[3]+VIA_R: return False
    for p in near(pads,q,4):
        d=d_pad(p,q)
        if p['net']!=GND:
            if d<VIA_R+CLR: return False
        elif p is target:
            if not p['ep'] and d<VIA_R+0.05: return False
        elif target is None:
            if d<VIA_R+0.25: return False
        elif d<VIA_R+0.1 and not p['ep']: return False
    for v in near(vias,q,2):
        if math.hypot(v['c'][0]-q[0],v['c'][1]-q[1])<v['r']+VIA_R+(CLR if v['net']!=GND else 0.2): return False
    for s in near(segs,q,3,'seg'):
        if s['net']!=GND and d_seg(s,q)<VIA_R+CLR: return False
    return True
def stub_ok(a,b,layer):
    seg=dict(a=a,b=b,w=STUB_W)
    n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/0.1)+1)
    for i in range(n+1):
        q=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)
        if not in_board(q,EDGE+STUB_W/2+0.02): return False
        for p in near(pads,q,4):
            if p['net']!=GND and layer in p['layers'] and d_pad(p,q)<STUB_W/2+CLR: return False
        for v in near(vias,q,2):
            if v['net']!=GND and math.hypot(v['c'][0]-q[0],v['c'][1]-q[1])<v['r']+STUB_W/2+CLR: return False
        for s in near(segs,q,3,'seg'):
            if s['net']!=GND and s['layer']==layer and d_seg(s,q)<STUB_W/2+CLR: return False
    return True
gnd_id=next(n[1].raw for n in children(root,'net') if n[2].value==GND)
targets=[p for p in pads if p['net']==GND and not p['thru']]
if GRID:
    n=0; step=2.0; x=BOARD[0]+1.0
    while x<BOARD[2]:
        y=BOARD[1]+1.0
        while y<BOARD[3]:
            q=(round(x,2),round(y,2))
            if via_ok(q,None) and all(math.hypot(v['c'][0]-q[0],v['c'][1]-q[1])>1.2 for v in vias):
                root.append([atom('via'),[atom('at'),atom(q[0]),atom(q[1])],[atom('size'),atom(VIA_D)],[atom('drill'),atom(0.2)],[atom('layers'),string('F.Cu'),string('B.Cu')],[atom('net'),atom(gnd_id)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
                vias.append(dict(c=q,r=VIA_R,net=GND)); n+=1
            y+=step
        x+=step
    open(board_path,'w').write(dump(root)+'\n'); print('grid stitching: added',n,'vias'); sys.exit(0)
only=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
added=0; failed=[]
for p in targets:
    key=f"{p['ref']}.{p['name']}"
    if only is not None and key not in only: continue
    c=p['c']
    # already has a GND via within 1.0 mm touching the pad? skip
    if any(v['net']==GND and math.hypot(v['c'][0]-c[0],v['c'][1]-c[1])<0.9 for v in vias) and only is None: continue
    pref=math.degrees(math.atan2(-(c[1]-p['fpc'][1]),c[0]-p['fpc'][0]))
    cands=[]
    if p['ep']: cands.append((0,0,c))
    r=0.5
    while r<=max_r+1e-9:
        for k in range(24):
            ang=k*15.0; dang=abs((ang-pref+180)%360-180)
            q=(round(c[0]+r*math.cos(math.radians(ang)),3), round(c[1]-r*math.sin(math.radians(ang)),3))
            cands.append((r,dang,q))
        r+=0.1
    cands.sort(key=lambda t:(t[0],t[1]))
    layer=p['layers'][0]
    for r,dang,q in cands:
        if via_ok(q,p) and (r==0 or stub_ok(c,q,layer)):
            root.append([atom('via'),[atom('at'),atom(q[0]),atom(q[1])],[atom('size'),atom(VIA_D)],[atom('drill'),atom(0.2)],[atom('layers'),string('F.Cu'),string('B.Cu')],[atom('net'),atom(gnd_id)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
            vias.append(dict(c=q,r=VIA_R,net=GND))
            if r>0:
                root.append([atom('segment'),[atom('start'),atom(c[0]),atom(c[1])],[atom('end'),atom(q[0]),atom(q[1])],[atom('width'),atom(STUB_W)],[atom('layer'),string(layer)],[atom('net'),atom(gnd_id)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
                segs.append(dict(a=c,b=q,w=STUB_W,layer=layer,net=GND))
            added+=1; break
    else:
        failed.append(key)
open(board_path,'w').write(dump(root)+'\n')
print('GND stitching: added',added,'vias; no spot for',len(failed),failed[:20])
