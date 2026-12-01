"""Stage the J2 battery-connector change on the clean 2026-11-18 22:03 board (step 12b8ec3)."""
import re, uuid, sys
base=open('/tmp/b_12b8ec3.kicad_pcb').read(); cur=open(sys.argv[1]).read()
def span(t,ref):
    i=t.find(f'(property "Reference" "{ref}"'); s=t.rfind('\t(footprint ',0,i)+1; d=0
    for k in range(s,len(t)):
        if t[k]=='(': d+=1
        elif t[k]==')':
            d-=1
            if d==0: return s,k+1
s,e=span(base,'J2'); cs,ce=span(cur,'J2'); newj2=cur[cs:ce]
assert 'JST_SH_SM03B' in newj2 and '(net "PACK_P")' in newj2
t=base[:s]+newj2+base[e:]
def move(t,ref,x,y):
    s,e=span(t,ref); b=re.sub(r'\(translate [-\d.]+ [-\d.]+\)',f'(translate {x} {y})',t[s:e],count=1); return t[:s]+b+t[e:]
t=move(t,'J3',106.7,93.6); t=move(t,'J5',119.35,93.2)
def seg_iter(t):
    return list(re.finditer(r'\t\(segment\n(.*?)\n\t\)\n',t,re.S))
def pts(b):
    a=re.search(r'\(start ([-\d.]+) ([-\d.]+)\)',b); e=re.search(r'\(end ([-\d.]+) ([-\d.]+)\)',b)
    return (a.group(1),a.group(2)),(e.group(1),e.group(2))
def drop_segments(t,pred):
    out=[];last=0;n=0
    for m in seg_iter(t):
        if pred(m.group(1)): out.append(t[last:m.start()]); last=m.end(); n+=1
    out.append(t[last:]); return ''.join(out),n
def newseg(a,b,w,layer,net):
    return f'\t(segment\n\t\t(start {a[0]} {a[1]})\n\t\t(end {b[0]} {b[1]})\n\t\t(width {w})\n\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
def add(t,segs):
    i=t.find('\t(segment\n'); return t[:i]+''.join(segs)+t[i:]
def setpt(t,old,new,kinds=('at','start','end')):
    for k in kinds: t=t.replace(f'({k} {old[0]} {old[1]})',f'({k} {new[0]} {new[1]})')
    return t
# 1. old J2 land stubs (B.Cu, at the removed lands)
old=[(95.05,105.895),(96.55,105.895),(95.9,105.68),(98.05,105.895)]
def near_old(b):
    if '"B.Cu"' not in b: return False
    return any(abs(float(p[0])-q[0])<0.31 and abs(float(p[1])-q[1])<0.51 for p in pts(b) for q in old)
t,n=drop_segments(t,near_old); print('old land stubs removed',n)
# 2. 3V3 via under J2 pad 1: delete it with its F.Cu stub and In2 drop (3V3 stays joined elsewhere; DRC checks)
V0=('111.5553','95.2115')
def drop_via(t,at):
    i=t.find(f'(at {at[0]} {at[1]})'); s=t.rfind('\t(via\n',0,i); e=t.find('\n\t)\n',i)+4
    assert s>0 and 'via' in t[s:s+8]; return t[:s]+t[e:]
t=drop_via(t,V0)
t,n=drop_segments(t,lambda b: V0 in pts(b)); print('3V3 via segments removed',n)
# 3. CHARGE_TEMP_OK via under J2 pad 3 -> right of the pad, B.Cu dogleg around it
C0=('114.4723','95.3836'); C1=('114.9','96.1')
t=t.replace(f'(at {C0[0]} {C0[1]})',f'(at {C1[0]} {C1[1]})')
t,n=drop_segments(t,lambda b: '"B.Cu"' in b and C0 in pts(b)); print('CTO B.Cu removed',n)
t=t.replace(f'(start {C0[0]} {C0[1]})',f'(start {C1[0]} {C1[1]})').replace(f'(end {C0[0]} {C0[1]})',f'(end {C1[0]} {C1[1]})')
t=add(t,[newseg(('113.5555','94.4115'),('114.5','94.4115'),0.15,'B.Cu','CHARGE_TEMP_OK'),
         newseg(('114.5','94.4115'),('114.9','94.8115'),0.15,'B.Cu','CHARGE_TEMP_OK'),
         newseg(('114.9','94.8115'),C1,0.15,'B.Cu','CHARGE_TEMP_OK')])
# 4. 3V3 via beside the nudged J5 tab, 0.12 right
t=setpt(t,('122.0404','93.9883'),('122.16','93.9883'))
# 5. old PACK_P branch to the removed lands: B.Cu stub, via and In1 run
P0=('96.9809','103.2033')
t,n=drop_segments(t,lambda b: P0 in pts(b) or (('100.229','103.2033') in pts(b) and '"In1.Cu"' in b)); print('old PACK_P branch removed',n)
t=drop_via(t,P0)
open(sys.argv[2],'w').write(t); print('staged')
