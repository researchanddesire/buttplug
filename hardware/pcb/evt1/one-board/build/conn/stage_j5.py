"""Swap J5 (tip NTC) from the vertical BM02B to the side-entry SM02B used by J3, same orientation."""
import re, uuid, sys
src, dst = sys.argv[1], sys.argv[2]
t=open(src).read()
def span(t,ref):
    i=t.find(f'(property "Reference" "{ref}"'); s=t.rfind('\t(footprint ',0,i)+1; d=0
    for k in range(s,len(t)):
        if t[k]=='(': d+=1
        elif t[k]==')':
            d-=1
            if d==0: return s,k+1
s,e=span(t,'J5'); j5=t[s:e]; a,b=span(t,'J3'); j3=t[a:b]
head=j5[:j5.index('\t\t(attr')]
head=head.replace('(footprint "EVT1:JST_SH_BM02B-SRSS-TB_1x02-1MP_P1.00mm_Vertical"','(footprint "PrototypeR0:JST_SH_SM02B-SRSS-TB_1x02-1MP_P1.00mm_Horizontal"')
head=re.sub(r'\(translate [-\d.]+ [-\d.]+\)','(translate 119.35 93.6)',head,count=1)
head=re.sub(r'\(descr "[^"]*"\)','(descr "JST SH series connector, SM02B-SRSS-TB (http://www.jst-mfg.com/product/pdf/eng/eSH.pdf), generated with kicad-footprint-generator")',head,flags=re.S)
tail=j3[j3.index('\t\t(attr'):]
tail=tail.replace('(net "MOTOR_P")','(net "TIP_NTC")').replace('(net "MOTOR_N")','(net "GND")')
tail=re.sub(r'\(uuid "[0-9a-f-]+"\)', lambda m:f'(uuid "{uuid.uuid4()}")', tail)
t=t[:s]+head+tail+t[e:]
def drop(t,tag,cond):
    out=[];last=0;n=0
    for m in re.finditer(r'\t\('+tag+r'\n(.*?)\n\t\)\n',t,re.S):
        if cond(m.group(1)): out.append(t[last:m.start()]); last=m.end(); n+=1
    out.append(t[last:]); return ''.join(out),n
# PACK_NTC via under the new pad 1, and its B.Cu / In2 legs that end on it
t,n1=drop(t,'via',lambda b:'(at 119.3 96.1)' in b)
t,n2=drop(t,'segment',lambda b:'(net "PACK_NTC")' in b and ('119.3 96.1)' in b))
# TIP_NTC B.Cu legs to the old vertical pad through the new mounting tab
t,n3=drop(t,'segment',lambda b:'(net "TIP_NTC")' in b and '"B.Cu"' in b and ('118.9 91.875)' in b or '117.734283 90.709283)' in b))
print('vias',n1,'pack_ntc segs',n2,'tip segs',n3)
open(dst,'w').write(t)
t=open(dst).read()
t,n4=drop(t,'segment',lambda b:'(net "TIP_NTC")' in b and '"B.Cu"' in b and '117.3262 93.2488)' in b)
t,n5=drop(t,'via',lambda b:'(at 120.336 92.511)' in b)
t,n6=drop(t,'segment',lambda b:'120.336 92.511)' in b)
print('gnd via',n5,'legs',n6)
print('tip stub segs',n4)
open(dst,'w').write(t)
