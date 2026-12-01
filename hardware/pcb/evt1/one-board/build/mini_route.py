"""Grid A* router for a few leftover connections: python3 -I build/mini_route.py board.kicad_pcb NET:REF.PAD:REF.PAD [...]
Routes on F.Cu, In2.Cu, B.Cu (In1 if ALLOW_IN1) with through vias, 0.15 mm clearance to other-net copper."""
import sys, math, heapq, uuid
sys.path.insert(0,'build'); from sx import *
G=0.1; CLR=0.11; VIA_R=0.225; W_DEFAULT=0.15
BOARD=(74.0,90.0,126.0,110.0); EDGE=0.3
LAYERS=['F.Cu','In2.Cu','B.Cu'] + (['In1.Cu'] if '--in1' in sys.argv else [])
WIDTH={'PACK_P':0.4,'SYS':0.4,'VBUS_CHG':0.3,'MOTOR_3V7':0.4,'MOTOR_P':0.25,'MOTOR_N':0.25,'DOCK_5V':0.3,'DOCK_FUSED':0.3,'3V3':0.3,'REG1_L1':0.4,'REG1_L2':0.4,'REG2_L1':0.4,'REG2_L2':0.4}
board_path=sys.argv[1]; jobs=[a for a in sys.argv[2:] if not a.startswith('--')]
root=parse(open(board_path).read())
netname={n[1].raw:n[2].value for n in children(root,'net')}; netid={v:k for k,v in netname.items()}
def rot(x,y,t):
    c=math.cos(math.radians(t)); s=math.sin(math.radians(t)); return (x*c+y*s,-x*s+y*c)
from padgeom import load_pads
pads=load_pads(root)
segs=[];vias=[]
for it in root:
    if not isinstance(it,list): continue
    if tag(it)=='segment':
        s=child(it,'start'); e=child(it,'end'); segs.append(dict(a=(fnum(s[1]),fnum(s[2])),b=(fnum(e[1]),fnum(e[2])),w=fnum(child(it,'width')[1]),layer=child(it,'layer')[1].value,net=netname[child(it,'net')[1].raw]))
    elif tag(it)=='via':
        a=child(it,'at'); vias.append(dict(c=(fnum(a[1]),fnum(a[2])),r=fnum(child(it,'size')[1])/2,net=netname[child(it,'net')[1].raw]))
keep_via=[]; keep_trk=[]
for z in children(root,'zone'):
    ko=child(z,'keepout')
    if not ko: continue
    pts=[(fnum(p[1]),fnum(p[2])) for p in children(child(child(z,'polygon'),'pts'),'xy')]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]; r=(min(xs),min(ys),max(xs),max(ys))
    lays=[l.value for l in (child(z,'layers') or child(z,'layer'))[1:]]
    if child(ko,'vias')[1].value=='not_allowed': keep_via.append(r)
    if child(ko,'tracks')[1].value=='not_allowed': keep_trk.append((r,lays))
NX=int((BOARD[2]-BOARD[0])/G)+1; NY=int((BOARD[3]-BOARD[1])/G)+1
def cell(x,y): return (int(round((x-BOARD[0])/G)), int(round((y-BOARD[1])/G)))
def pos(ix,iy): return (BOARD[0]+ix*G, BOARD[1]+iy*G)
def d_pad(p,q):
    u,v=rot(q[0]-p['c'][0],q[1]-p['c'][1],-p['a'])
    if p['shape']=='circle': return math.hypot(u,v)-p['sx']/2
    return math.hypot(max(abs(u)-p['sx']/2,0),max(abs(v)-p['sy']/2,0))
def d_seg(s,q):
    ax,ay=s['a']; bx,by=s['b']; qx,qy=q; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
    t=0 if L2==0 else max(0,min(1,((qx-ax)*dx+(qy-ay)*dy)/L2)); return math.hypot(qx-(ax+t*dx),qy-(ay+t*dy))-s['w']/2
def mark(grid, bbox, fn):
    x0,y0=cell(bbox[0],bbox[1]); x1,y1=cell(bbox[2],bbox[3])
    for iy in range(max(0,y0),min(NY-1,y1)+1):
        row=grid[iy]
        for ix in range(max(0,x0),min(NX-1,x1)+1):
            if not row[ix] and fn(pos(ix,iy)): row[ix]=True
def build_blocked(net, halfw):
    """blocked[layer][iy][ix]: a track centre of this net cannot be here"""
    bl={L:[[False]*NX for _ in range(NY)] for L in LAYERS}
    m=halfw+CLR
    for L in LAYERS:
        g=bl[L]
        for iy in range(NY):
            for ix in range(NX):
                x,y=pos(ix,iy)
                if x<BOARD[0]+EDGE+halfw or x>BOARD[2]-EDGE-halfw or y<BOARD[1]+EDGE+halfw or y>BOARD[3]-EDGE-halfw: g[iy][ix]=True
        for r,lays in keep_trk:
            if L in lays: mark(g,(r[0]-m,r[1]-m,r[2]+m,r[3]+m),lambda q:True)
    for p in pads:
        if p['net']==net: continue
        R=max(p['sx'],p['sy'])/2+m
        for L in p['layers']:
            if L in bl: mark(bl[L],(p['c'][0]-R,p['c'][1]-R,p['c'][0]+R,p['c'][1]+R),lambda q,p=p:d_pad(p,q)<m)
    for s in segs:
        if s['net']==net or s['layer'] not in bl: continue
        R=s['w']/2+m
        mark(bl[s['layer']],(min(s['a'][0],s['b'][0])-R,min(s['a'][1],s['b'][1])-R,max(s['a'][0],s['b'][0])+R,max(s['a'][1],s['b'][1])+R),lambda q,s=s:d_seg(s,q)<m)
    for v in vias:
        if v['net']==net: continue
        R=v['r']+m
        for L in LAYERS: mark(bl[L],(v['c'][0]-R,v['c'][1]-R,v['c'][0]+R,v['c'][1]+R),lambda q,v=v:math.hypot(q[0]-v['c'][0],q[1]-v['c'][1])<R)
    return bl
def build_viaok(net):
    ok=[[True]*NX for _ in range(NY)]; m=VIA_R+CLR
    for iy in range(NY):
        for ix in range(NX):
            x,y=pos(ix,iy)
            if x<BOARD[0]+EDGE+VIA_R+0.05 or x>BOARD[2]-EDGE-VIA_R-0.05 or y<BOARD[1]+EDGE+VIA_R+0.05 or y>BOARD[3]-EDGE-VIA_R-0.05: ok[iy][ix]=False
    def block(bbox,fn):
        x0,y0=cell(bbox[0],bbox[1]); x1,y1=cell(bbox[2],bbox[3])
        for iy in range(max(0,y0),min(NY-1,y1)+1):
            for ix in range(max(0,x0),min(NX-1,x1)+1):
                if ok[iy][ix] and fn(pos(ix,iy)): ok[iy][ix]=False
    for r in keep_via: block((r[0]-VIA_R,r[1]-VIA_R,r[2]+VIA_R,r[3]+VIA_R),lambda q:True)
    for p in pads:
        R=max(p['sx'],p['sy'])/2+m
        mm=m if p['net']!=net else VIA_R+0.05
        block((p['c'][0]-R,p['c'][1]-R,p['c'][0]+R,p['c'][1]+R),lambda q,p=p,mm=mm:d_pad(p,q)<mm)
    for s in segs:
        if s['net']==net: continue
        R=s['w']/2+m
        block((min(s['a'][0],s['b'][0])-R,min(s['a'][1],s['b'][1])-R,max(s['a'][0],s['b'][0])+R,max(s['a'][1],s['b'][1])+R),lambda q,s=s:d_seg(s,q)<m)
    for v in vias:
        R=v['r']+VIA_R+0.2
        block((v['c'][0]-R,v['c'][1]-R,v['c'][0]+R,v['c'][1]+R),lambda q,v=v:math.hypot(q[0]-v['c'][0],q[1]-v['c'][1])<R)
    return ok
def pad_cells(p):
    out=[]; R=max(p['sx'],p['sy'])/2
    x0,y0=cell(p['c'][0]-R,p['c'][1]-R); x1,y1=cell(p['c'][0]+R,p['c'][1]+R)
    for iy in range(y0,y1+1):
        for ix in range(x0,x1+1):
            if d_pad(p,pos(ix,iy))<-0.02: out.append((ix,iy))
    if not out: out=[cell(*p['c'])]
    return out
def astar(bl,viaok,starts,goals,start_layers,goal_layers,free_trans=frozenset(),extra_goals=frozenset()):
    goalset=set((L,c) for L in goal_layers for c in goals)|set(extra_goals)
    gx=sum(c[0] for c in goals)/len(goals); gy=sum(c[1] for c in goals)/len(goals)
    def h(L,ix,iy): return math.hypot(ix-gx,iy-gy)
    VIA_COST=12; LAY_COST=0.05
    openq=[]; best={}
    for L in start_layers:
        for c in starts:
            if not bl[L][c[1]][c[0]]:
                best[(L,c)]=0; heapq.heappush(openq,(h(L,*c),0,(L,c),None))
    came={}
    while openq:
        f,g,node,parent=heapq.heappop(openq)
        if node in came: continue
        came[node]=parent
        if node in goalset:
            path=[]; n=node
            while n is not None: path.append(n); n=came[n]
            return path[::-1]
        L,(ix,iy)=node
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            nx,ny=ix+dx,iy+dy
            if nx<0 or ny<0 or nx>=NX or ny>=NY or bl[L][ny][nx]: continue
            if dx and dy and (bl[L][iy][nx] or bl[L][ny][ix]): continue
            ng=g+(1.4142 if dx and dy else 1)
            k=(L,(nx,ny))
            if ng<best.get(k,1e18): best[k]=ng; heapq.heappush(openq,(ng+h(L,nx,ny),ng,k,node))
        if viaok[iy][ix] or (ix,iy) in free_trans:
            for L2 in LAYERS:
                if L2==L or bl[L2][iy][ix]: continue
                k=(L2,(ix,iy)); ng=g+(0.5 if (ix,iy) in free_trans else VIA_COST)
                if ng<best.get(k,1e18): best[k]=ng; heapq.heappush(openq,(ng+h(L2,ix,iy),ng,k,node))
    return None
def add_route(path,net,w,free_trans=frozenset()):
    nid=netid[net]; out=[]
    i=0
    while i<len(path):
        L,c=path[i]; j=i
        while j+1<len(path) and path[j+1][0]==L: j+=1
        pts=[pos(*path[k][1]) for k in range(i,j+1)]
        # merge collinear
        simp=[pts[0]]
        for k in range(1,len(pts)-1):
            (ax,ay),(bx,by),(cx,cy)=simp[-1],pts[k],pts[k+1]
            if abs((bx-ax)*(cy-by)-(by-ay)*(cx-bx))>1e-9: simp.append(pts[k])
        simp.append(pts[-1])
        for a,b in zip(simp,simp[1:]):
            if a!=b:
                root.append([atom('segment'),[atom('start'),atom(round(a[0],4)),atom(round(a[1],4))],[atom('end'),atom(round(b[0],4)),atom(round(b[1],4))],[atom('width'),atom(w)],[atom('layer'),string(L)],[atom('net'),atom(nid)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
                segs.append(dict(a=a,b=b,w=w,layer=L,net=net))
        if j+1<len(path) and path[j][1] not in free_trans:
            q=pos(*path[j][1])
            root.append([atom('via'),[atom('at'),atom(round(q[0],4)),atom(round(q[1],4))],[atom('size'),atom(0.45)],[atom('drill'),atom(0.2)],[atom('layers'),string('F.Cu'),string('B.Cu')],[atom('net'),atom(nid)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
            vias.append(dict(c=q,r=VIA_R,net=net))
        i=j+1
import json, re
def item_targets(desc,p):
    """cells+layers for a DRC item"""
    m=re.match(r'Pad (\S+) \[([^\]]+)\] of (\S+) ',desc)
    if m:
        pad=next(x for x in pads if x['key']==m.group(3)+'.'+m.group(1)); return pad_cells(pad),[L for L in pad['layers'] if L in LAYERS],m.group(2)
    m=re.match(r'Track \[([^\]]+)\] on (\S+),',desc)
    if m:
        L=m.group(2); q=(p['x'],p['y'])
        s=min((x for x in segs if x['layer']==L and x['net']==m.group(1)),key=lambda x:d_seg(x,q))
        n=max(2,int(math.hypot(s['b'][0]-s['a'][0],s['b'][1]-s['a'][1])/G)+1)
        cells=sorted(set(cell(s['a'][0]+(s['b'][0]-s['a'][0])*i/n,s['a'][1]+(s['b'][1]-s['a'][1])*i/n) for i in range(n+1)))
        return cells,[L] if L in LAYERS else [],m.group(1)
    m=re.match(r'Via \[([^\]]+)\]',desc)
    if m: return [cell(p['x'],p['y'])],LAYERS,m.group(1)
    raise ValueError(desc)
jobs=[]
if '--drc' in sys.argv:
    d=json.load(open(sys.argv[sys.argv.index('--drc')+1]))
    want_gnd='--gnd' in sys.argv
    for v in d['unconnected_items']:
        isg='[GND]' in v['items'][0]['description']
        if isg!=want_gnd: continue
        jobs.append(v['items'])
def nearest_gnd_via(q):
    best=None
    for v in vias:
        if v['net']!='GND': continue
        dd=math.hypot(v['c'][0]-q[0],v['c'][1]-q[1])
        if best is None or dd<best[0]: best=(dd,v)
    return best[1] if best else None
def start_cluster(net,desc,p):
    """ids of segments/vias/pads connected (geometrically) to the DRC item"""
    items=[('s',x) for x in segs if x['net']==net]+[('v',x) for x in vias if x['net']==net]+[('p',x) for x in pads if x['net']==net]
    idx={id(x):i for i,(k,x) in enumerate(items)}
    par=list(range(len(items)))
    def find(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    def union(i,j): par[find(i)]=find(j)
    def seg_pts(x): return (x['a'],x['b'])
    for i,(k,x) in enumerate(items):
        for j in range(i+1,len(items)):
            k2,y=items[j]; t=False
            if k=='s' and k2=='s':
                if x['layer']==y['layer']: t=any(d_seg(y,q)<=0.03 for q in seg_pts(x)) or any(d_seg(x,q)<=0.03 for q in seg_pts(y))
            elif {k,k2}=={'s','v'}:
                sgm,v=(x,y) if k=='s' else (y,x); t=any(math.hypot(q[0]-v['c'][0],q[1]-v['c'][1])<=v['r']+0.03 for q in seg_pts(sgm))
            elif {k,k2}=={'s','p'}:
                sgm,pd=(x,y) if k=='s' else (y,x); t=sgm['layer'] in pd['layers'] and any(d_pad(pd,q)<=0.03 for q in seg_pts(sgm))
            elif {k,k2}=={'v','p'}:
                v,pd=(x,y) if k=='v' else (y,x); t=d_pad(pd,v['c'])<=v['r']
            if t: union(i,j)
    # locate the start item
    m=re.match(r'Pad (\S+) \[([^\]]+)\] of (\S+) ',desc)
    if m: start=next(x for x in pads if x['key']==m.group(3)+'.'+m.group(1))
    elif desc.startswith('Track'):
        L=re.match(r'Track \[([^\]]+)\] on (\S+),',desc).group(2); q=(p['x'],p['y'])
        start=min((x for x in segs if x['layer']==L and x['net']==net),key=lambda x:d_seg(x,q))
    else:
        q=(p['x'],p['y']); start=min((x for x in vias if x['net']==net),key=lambda x:math.hypot(x['c'][0]-q[0],x['c'][1]-q[1]))
    r=find(idx[id(start)])
    return set(id(x) for i,(k,x) in enumerate(items) if find(i)==r)
def jobkey(items):
    pp=sum(1 for i in items if i['description'].startswith('Pad'))
    d=math.hypot(items[0]['pos']['x']-items[1]['pos']['x'],items[0]['pos']['y']-items[1]['pos']['y'])
    return (-pp,d)
jobs.sort(key=jobkey)
ok_all=True; done=0
for items in jobs:
    try:
        a_desc=items[0]['description']; b_desc=items[1]['description']
        if a_desc.startswith('Zone') and not b_desc.startswith('Zone'): a_desc,b_desc=b_desc,a_desc; items=[items[1],items[0]]
        net=item_targets(a_desc,items[0]['pos'])[2]
        # start from the smaller cluster
        if not b_desc.startswith('Zone'):
            ca=start_cluster(net,a_desc,items[0]['pos']); cb=start_cluster(net,b_desc,items[1]['pos'])
            if len(cb)<len(ca): a_desc,b_desc=b_desc,a_desc; items=[items[1],items[0]]
        a_cells,a_lay,net=item_targets(a_desc,items[0]['pos'])
        if b_desc.startswith('Zone') or net=='GND':
            v=nearest_gnd_via((items[0]['pos']['x'],items[0]['pos']['y']))
            if v is None: print('skip (no GND via)',a_desc); continue
            b_cells,b_lay=[cell(*v['c'])],LAYERS
        else:
            b_cells,b_lay,_=item_targets(b_desc,items[1]['pos'])
    except (StopIteration,ValueError) as e: print('skip',items[0]['description'][:50],e); continue
    wmax=WIDTH.get(net,W_DEFAULT)
    for desc in (a_desc,b_desc):
        m=re.match(r'Pad (\S+) \[([^\]]+)\] of (\S+) ',desc)
        if m:
            pad=next(x for x in pads if x['key']==m.group(3)+'.'+m.group(1)); wmax=min(wmax,round(min(pad['sx'],pad['sy']),2))
    wmax=max(wmax,0.15)
    routed=False
    for w in sorted(set([wmax,0.2,0.15]),reverse=True):
        if w>wmax: continue
        bl=build_blocked(net,w/2); viaok=build_viaok(net)
        for desc in (a_desc,b_desc):
            m=re.match(r'Pad (\S+) \[([^\]]+)\] of (\S+) ',desc)
            if not m: continue
            pad=next(x for x in pads if x['key']==m.group(3)+'.'+m.group(1)); R=max(pad['sx'],pad['sy'])/2
            x0,y0=cell(pad['c'][0]-R,pad['c'][1]-R); x1,y1=cell(pad['c'][0]+R,pad['c'][1]+R)
            for L in [l for l in pad['layers'] if l in LAYERS]:
                for iy in range(max(0,y0),min(NY-1,y1)+1):
                    for ix in range(max(0,x0),min(NX-1,x1)+1):
                        if d_pad(pad,pos(ix,iy))<-(w/2-0.02): bl[L][iy][ix]=False
        ft=frozenset(cell(*v['c']) for v in vias if v['net']==net)
        own=start_cluster(net,a_desc,items[0]['pos'])
        eg=set()
        for v in vias:
            if v['net']==net and id(v) not in own:
                for L in LAYERS: eg.add((L,cell(*v['c'])))
        for sgm in segs:
            if sgm['net']!=net or sgm['layer'] not in LAYERS or id(sgm) in own: continue
            n=max(2,int(math.hypot(sgm['b'][0]-sgm['a'][0],sgm['b'][1]-sgm['a'][1])/G)+1)
            for i in range(n+1): eg.add((sgm['layer'],cell(sgm['a'][0]+(sgm['b'][0]-sgm['a'][0])*i/n,sgm['a'][1]+(sgm['b'][1]-sgm['a'][1])*i/n)))
        for pd in pads:
            if pd['net']==net and id(pd) not in own:
                for L in [l for l in pd['layers'] if l in LAYERS]:
                    for c in pad_cells(pd): eg.add((L,c))
        eg-= set((L,c) for L in LAYERS for c in a_cells)
        path=astar(bl,viaok,a_cells,b_cells,a_lay,b_lay,ft,frozenset(eg))
        if path is None: continue
        nv=sum(1 for i in range(1,len(path)) if path[i][0]!=path[i-1][0] and path[i][1] not in ft)
        add_route(path,net,w,ft); done+=1; routed=True
        print('routed',net,a_desc[:30],'->',b_desc[:30],'cells',len(path),'vias',nv,'w',w); break
    if not routed: print('FAILED',net,a_desc[:40],'->',b_desc[:40]); ok_all=False
open(board_path,'w').write(dump(root)+'\n')
print('mini-route done',done,'of',len(jobs))
