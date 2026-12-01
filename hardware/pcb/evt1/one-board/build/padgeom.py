"""Pad geometry shared by the stitching and grid-routing scripts (custom pads use their primitives' bbox)."""
import math
from sx import *
def rot(x,y,t):
    c=math.cos(math.radians(t)); s=math.sin(math.radians(t)); return (x*c+y*s,-x*s+y*c)
def load_pads(root):
    pads=[]
    for fp in children(root,'footprint'):
        ref=ref_of(fp); at=child(fp,'at'); X,Y=fnum(at[1]),fnum(at[2]); th=fnum(at[3]) if len(at)>3 else 0.0
        side=child(fp,'layer')[1].value
        for p in children(fp,'pad'):
            pat=child(p,'at'); x,y=fnum(pat[1]),fnum(pat[2]); a=fnum(pat[3]) if len(pat)>3 else 0.0
            sz=child(p,'size'); sx,sy=fnum(sz[1]),fnum(sz[2]); shape=p[3].value
            lay=[l.value for l in child(p,'layers')[1:]]
            if not any(l.endswith('.Cu') or l=='*.Cu' for l in lay): continue   # paste/mask-only helper pads
            net=child(p,'net'); thru=p[2].value in ('thru_hole','np_thru_hole')
            layers=['F.Cu','In1.Cu','In2.Cu','B.Cu'] if thru or '*.Cu' in lay else [l for l in lay if l.endswith('.Cu')]
            gx,gy=rot(x,y,th); cx,cy=X+gx,Y+gy
            if shape=='custom':
                xs=[];ys=[]
                prim=child(p,'primitives') or []
                for g in prim:
                    if not isinstance(g,list): continue
                    if tag(g)=='gr_poly':
                        for q in children(child(g,'pts'),'xy'): xs.append(fnum(q[1])); ys.append(fnum(q[2]))
                    elif tag(g)=='gr_circle':
                        c=child(g,'center'); e=child(g,'end'); r=math.hypot(fnum(e[1])-fnum(c[1]),fnum(e[2])-fnum(c[2]))
                        xs+=[fnum(c[1])-r,fnum(c[1])+r]; ys+=[fnum(c[2])-r,fnum(c[2])+r]
                    else:
                        w=0
                        st=child(g,'stroke'); 
                        if st and child(st,'width'): w=fnum(child(st,'width')[1])/2
                        for k in ('start','end','mid'):
                            c=child(g,k)
                            if c: xs+=[fnum(c[1])-w,fnum(c[1])+w]; ys+=[fnum(c[2])-w,fnum(c[2])+w]
                xs+=[-sx/2,sx/2]; ys+=[-sy/2,sy/2]
                ox,oy=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2
                sx,sy=max(xs)-min(xs),max(ys)-min(ys); shape='rect'
                dx,dy=rot(ox,oy,a); cx,cy=cx+dx,cy+dy
            drill=child(p,'drill')
            if p[2].value=='np_thru_hole': sx+=0.2; sy+=0.2   # hole-to-copper rule 0.2 mm
            pads.append(dict(c=(cx,cy),sx=sx,sy=sy,a=a,shape=shape,layers=layers,net=net[2].value if net else None,ref=ref,name=p[1].value,key=f'{ref}.{p[1].value}',fpc=(X,Y),side=side,thru=thru,
                             drill=fnum(drill[1]) if drill and len(drill)>1 and not isinstance(drill[1],list) else None,
                             ep=(p[1].value in ('9','10','17') and sx>1.2 and sy>1.2)))
    return pads
