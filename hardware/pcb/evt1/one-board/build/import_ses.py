"""Import Freerouting session copper (wires, vias) into the board file."""
import sys, re, uuid
sys.path.insert(0,'build'); from sx import *
board_path, ses_path = sys.argv[1], sys.argv[2]
root=parse(open(board_path).read())
nets={n[2].value:n[1].raw for n in children(root,'net')}
# drop existing unlocked copper
root[:]=[it for it in root if not (isinstance(it,list) and tag(it) in ('segment','via','arc') and not any(isinstance(a,Atom) and a.raw=='locked' for a in it))]
ses=parse(open(ses_path).read())
routes=child(ses,'routes'); res=child(routes,'resolution'); unit=res[1].value; div=float(res[2].value)
scale={'um':1e-3,'mm':1.0,'nm':1e-6}[unit]/div
def mm(v): return round(float(v.value)*scale,4)
added=0; minw=None; dropped=0
for net in children(child(routes,'network_out'),'net'):
    name=net[1].value; nid=nets[name]
    for it in net[2:]:
        if tag(it)=='wire':
            path=child(it,'path'); layer=path[1].value; w=mm(path[2])
            pts=[(mm(path[i]),-mm(path[i+1])) for i in range(3,len(path),2)]
            if w<0.1: w=0.1
            minw=w if minw is None else min(minw,w)
            for a,b in zip(pts,pts[1:]):
                if a==b: continue
                root.append([atom('segment'),[atom('start'),atom(a[0]),atom(a[1])],[atom('end'),atom(b[0]),atom(b[1])],[atom('width'),atom(w)],[atom('layer'),string(layer)],[atom('net'),atom(nid)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
                added+=1
        elif tag(it)=='via':
            m=re.fullmatch(r'Via\[0-3\]_(\d+):(\d+)_um', it[1].value); size=int(m[1])/1000; drill=int(m[2])/1000
            x=mm(it[2]); y=-mm(it[3])
            root.append([atom('via'),[atom('at'),atom(x),atom(y)],[atom('size'),atom(size)],[atom('drill'),atom(drill)],[atom('layers'),string('F.Cu'),string('B.Cu')],[atom('net'),atom(nid)],[atom('tstamp'),atom(str(uuid.uuid4()))]])
            added+=1
open(board_path,'w').write(dump(root)+'\n')
print('imported',added,'copper items; min width',minw,'; dropped narrow wires',dropped)
