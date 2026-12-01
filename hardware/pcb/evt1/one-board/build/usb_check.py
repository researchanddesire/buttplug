"""Report routed length, layers and via count per net (USB and power)."""
import sys, math, collections
sys.path.insert(0,'build'); from sx import *
root=parse(open(sys.argv[1]).read()); netname={n[1].raw:n[2].value for n in children(root,'net')}
L=collections.defaultdict(float); V=collections.Counter(); LAY=collections.defaultdict(set); W=collections.defaultdict(set)
for it in root:
    if not isinstance(it,list): continue
    if tag(it)=='segment':
        s=child(it,'start'); e=child(it,'end'); n=netname[child(it,'net')[1].raw]
        L[n]+=math.hypot(fnum(e[1])-fnum(s[1]),fnum(e[2])-fnum(s[2])); LAY[n].add(child(it,'layer')[1].value); W[n].add(fnum(child(it,'width')[1]))
    elif tag(it)=='via': V[netname[child(it,'net')[1].raw]]+=1
for n in sys.argv[2:]: print(f'{n:16s} {L[n]:6.2f} mm  vias {V[n]}  layers {sorted(LAY[n])}  widths {sorted(W[n])}')
