"""delete segments of NET whose both ends lie in box: cut_box.py board NET x0 y0 x1 y1 [layer]"""
import sys; sys.path.insert(0,'build'); from sx import *
b,net=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(float,sys.argv[3:7]); lay=sys.argv[7] if len(sys.argv)>7 else None
root=parse(open(b).read()); nn={n[1].raw:n[2].value for n in children(root,'net')}; keep=[]; cut=0
for it in root:
    if isinstance(it,list) and tag(it)=='segment' and nn[child(it,'net')[1].raw]==net and (lay is None or child(it,'layer')[1].value==lay):
        s=child(it,'start'); e=child(it,'end')
        if all(x0<=fnum(p[1])<=x1 and y0<=fnum(p[2])<=y1 for p in (s,e)): cut+=1; continue
    keep.append(it)
root[:]=keep; open(b,'w').write(dump(root)+'\n'); print('cut',cut,net,'segments')
