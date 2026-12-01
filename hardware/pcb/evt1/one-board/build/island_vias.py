"""Add a GND via inside every outer-layer GND pour region that has none. usage: island_vias.py board.kicad_pcb filled_copy.kicad_pcb"""
import sys, math, uuid
sys.argv=[sys.argv[0],sys.argv[1],'1.6']+sys.argv[2:]
src=open('build/stitch_gnd.py').read(); src=src[:src.index("gnd_id=next")]
exec(src)
AVOID=[(101.2,97.6,102.5,98.9)]
def avoided(q): return any(a[0]<=q[0]<=a[2] and a[1]<=q[1]<=a[3] for a in AVOID)
gnd_id=next(n[1].raw for n in children(root,'net') if n[2].value==GND)
froot=parse(open(sys.argv[3]).read())
gv=[v['c'] for v in vias if v['net']==GND]+[p['c'] for p in pads if p['net']==GND and p['thru']]
def inside(poly,q):
    x,y=q; n=len(poly); ins=False; j=n-1
    for i in range(n):
        xi,yi=poly[i]; xj,yj=poly[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi: ins=not ins
        j=i
    return ins
def edge_dist(poly,q):
    best=1e9
    for i in range(len(poly)):
        ax,ay=poly[i]; bx,by=poly[(i+1)%len(poly)]; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
        t=0 if L2==0 else max(0,min(1,((q[0]-ax)*dx+(q[1]-ay)*dy)/L2)); best=min(best,math.hypot(q[0]-(ax+t*dx),q[1]-(ay+t*dy)))
    return best
added=0; missed=0
for z in children(froot,'zone'):
    polys=children(z,'filled_polygon')
    if not polys: continue
    L=child(z,'layer')[1].value
    if L not in ('F.Cu','B.Cu'): continue
    for fp in polys:
        pts=[(fnum(p[1]),fnum(p[2])) for p in children(child(fp,'pts'),'xy')]
        if any(inside(pts,c) for c in gv): continue
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        best=None
        x=min(xs)
        while x<=max(xs):
            y=min(ys)
            while y<=max(ys):
                q=(round(x,2),round(y,2))
                if inside(pts,q):
                    d=edge_dist(pts,q)
                    if d>=VIA_R and not avoided(q) and via_ok(q,None) and (best is None or d>best[0]): best=(d,q)
                y+=0.1
            x+=0.1
        if best:
            q=best[1]
            root.append([atom('via'),[atom('at'),atom(q[0]),atom(q[1])],[atom('size'),atom(VIA_D)],[atom('drill'),atom(0.2)],[atom('layers'),string('F.Cu'),string('B.Cu')],[atom('net'),atom(gnd_id)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
            vias.append(dict(c=q,r=VIA_R,net=GND)); gv.append(q); added+=1
            print('island',L,[round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1)],'via at',q,'edge dist',round(best[0],2))
        else:
            # rip a small hole: the interior point farthest from the island edge, clear of pads
            cand=None
            x=min(xs)
            while x<=max(xs):
                y=min(ys)
                while y<=max(ys):
                    q=(round(x,2),round(y,2))
                    if inside(pts,q):
                        d=edge_dist(pts,q)
                        padok=all(p['net']==GND or d_pad(p,q)>=VIA_R+CLR for p in near(pads,q,4)) and in_board(q,EDGE+VIA_R+0.05) and not any(k[0]-VIA_R<q[0]<k[2]+VIA_R and k[1]-VIA_R<q[1]<k[3]+VIA_R for k in keep)
                        if d>=VIA_R and padok and not avoided(q) and (cand is None or d>cand[0]): cand=(d,q)
                    y+=0.1
                x+=0.1
            if cand is None: missed+=1; print('island',L,[round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1)],'NO SITE even with rip'); continue
            q=cand[1]; R=VIA_R+CLR+0.02; keepl=[]; ripped=[]
            for it in root:
                if isinstance(it,list) and tag(it)=='segment' and netname[child(it,'net')[1].raw]!=GND:
                    sg=child(it,'start'); e=child(it,'end'); sd=dict(a=(fnum(sg[1]),fnum(sg[2])),b=(fnum(e[1]),fnum(e[2])),w=fnum(child(it,'width')[1]))
                    if d_seg(sd,q)<R: ripped.append(netname[child(it,'net')[1].raw]); continue
                if isinstance(it,list) and tag(it)=='via' and netname[child(it,'net')[1].raw]!=GND:
                    a=child(it,'at')
                    if math.hypot(fnum(a[1])-q[0],fnum(a[2])-q[1])<fnum(child(it,'size')[1])/2+VIA_R+0.2: ripped.append(netname[child(it,'net')[1].raw]); continue
                keepl.append(it)
            root[:]=keepl
            segs[:]=[sg for sg in segs if sg['net']==GND or d_seg(sg,q)>=R]
            vias[:]=[v for v in vias if v['net']==GND or math.hypot(v['c'][0]-q[0],v['c'][1]-q[1])>=v['r']+VIA_R+0.2]
            root.append([atom('via'),[atom('at'),atom(q[0]),atom(q[1])],[atom('size'),atom(VIA_D)],[atom('drill'),atom(0.2)],[atom('layers'),string('F.Cu'),string('B.Cu')],[atom('net'),atom(gnd_id)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
            vias.append(dict(c=q,r=VIA_R,net=GND)); gv.append(q); added+=1
            print('island',L,[round(min(xs),1),round(min(ys),1),round(max(xs),1),round(max(ys),1)],'RIPPED',len(ripped),sorted(set(ripped)),'via at',q)
open(board_path,'w').write(dump(root)+'\n'); print('island vias added',added,'missed',missed)
