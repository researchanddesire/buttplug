"""Rip non-GND copper crossing a box (all layers): rip_box.py board x0 y0 x1 y1 [--dry]"""
import sys; sys.path.insert(0,'build'); from sx import *
b=sys.argv[1]; x0,y0,x1,y1=map(float,sys.argv[2:6]); dry='--dry' in sys.argv
root=parse(open(b).read()); nn={n[1].raw:n[2].value for n in children(root,'net')}; keep=[]; cut=[]
def segbox(a,b_):
    return not (max(a[0],b_[0])<x0 or min(a[0],b_[0])>x1 or max(a[1],b_[1])<y0 or min(a[1],b_[1])>y1)
for it in root:
    if isinstance(it,list) and tag(it) in ('segment','via'):
        n=nn[child(it,'net')[1].raw]
        if n!='GND':
            if tag(it)=='segment':
                s=child(it,'start'); e=child(it,'end')
                if segbox((fnum(s[1]),fnum(s[2])),(fnum(e[1]),fnum(e[2]))): cut.append((n,child(it,'layer')[1].value)); continue
            else:
                a=child(it,'at'); q=(fnum(a[1]),fnum(a[2]))
                if x0-0.3<=q[0]<=x1+0.3 and y0-0.3<=q[1]<=y1+0.3: cut.append((n,'via')); continue
    keep.append(it)
import collections; print('box',x0,y0,x1,y1,'rip',len(cut),dict(collections.Counter(n for n,_ in cut)))
if not dry: root[:]=keep; open(b,'w').write(dump(root)+'\n')
