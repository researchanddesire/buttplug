import sys, math; sys.path.insert(0,'build'); from sx import *; from padgeom import load_pads
src='build/final-pre-save.kicad_pcb'; dst='compass-one-board.kicad_pcb'
root=parse(open(src).read()); nn={n[1].raw:n[2].value for n in children(root,'net')}; nid={v:k for k,v in nn.items()}
PN=nid['PACK_NTC']
def fp_by_ref(ref): return next(fp for fp in children(root,'footprint') if ref_of(fp)==ref)
def set_value(fp,v):
    for t in children(fp,'fp_text'):
        if t[1].value=='value': t[2]=string(v)
def set_prop(fp,name,v):
    for p in children(fp,'property'):
        if p[1].value==name: p[2]=string(v); return
    fp.insert(3,[atom('property'),string(name),string(v)])
pads_before=load_pads(root)
cut_pts=[p for p in pads_before if p['key'] in ('R88.1','R42.2')]
# J2
j2=fp_by_ref('J2'); j2[1]=string('PackPigtailR35:Pack_Pigtail_3Net_4Land'); set_value(j2,'PACK_PIGTAIL_3NET_4LAND'); set_prop(j2,'Footprint','PackPigtailR35:Pack_Pigtail_3Net_4Land')
set_prop(j2,'ReviewNote','Copper-only hand-solder lands for the 3-wire protected pack: 1 PACK_P red, 2 GND black (two lands), 3 PACK_NTC white/yellow (pack internal NTC). Former pad 4 PACK_GUARD removed 2026-11-18.')
d=child(j2,'descr'); d[1]=string('Three-net four-land soldered pack interface for a 3-wire protected pack (P+, P-, internal NTC); two distinct GND pad2 lands; no populated header or paste')
j2[:]=[x for x in j2 if not (isinstance(x,list) and tag(x)=='pad' and x[1].value=='4')]
# R42 / R88 nets and values
r42=fp_by_ref('R42'); set_value(r42,'470k 1%'); set_prop(r42,'Manufacturer Part Number','0402WGF4703TCE')
for p in children(r42,'pad'):
    if p[1].value=='2': child(p,'net')[1]=atom(PN); child(p,'net')[2]=string('PACK_NTC')
r88=fp_by_ref('R88')
for p in children(r88,'pad'):
    if p[1].value=='1': child(p,'net')[1]=atom(PN); child(p,'net')[2]=string('PACK_NTC')
set_prop(r88,'ReviewNote','Series 10k from the BQ24074 TS node (pack NTC) to AIN2')
# J8 out
root[:]=[it for it in root if not (isinstance(it,list) and tag(it)=='footprint' and ref_of(it)=='J8')]
# DNP guard chain
for ref in ('R43','R44','R45','U8'):
    fp=fp_by_ref(ref); a=child(fp,'attr')
    for tok in ('dnp','exclude_from_bom'):
        if not any(isinstance(x,Atom) and x.raw==tok for x in a[1:]): a.append(atom(tok))
# copper: clear PACK_MON_NTC and PACK_GUARD, cut stubs at the re-netted pads
def touches(seg,p):
    for q in (seg['a'],seg['b']):
        u,v=q[0]-p['c'][0],q[1]-p['c'][1]; c=math.cos(math.radians(-p['a'])); s=math.sin(math.radians(-p['a'])); x,y=u*c+v*s,-u*s+v*c
        if abs(x)<=p['sx']/2+0.05 and abs(y)<=p['sy']/2+0.05: return True
    return False
keep=[]; cut=0
for it in root:
    if isinstance(it,list) and tag(it) in ('segment','via','arc'):
        n=nn[child(it,'net')[1].raw]
        if n in ('PACK_MON_NTC','PACK_GUARD'): cut+=1; continue
        if tag(it)=='segment':
            s=child(it,'start'); e=child(it,'end'); seg=dict(a=(fnum(s[1]),fnum(s[2])),b=(fnum(e[1]),fnum(e[2])))
            if any(touches(seg,p) for p in cut_pts): cut+=1; continue
    keep.append(it)
root[:]=keep
open(dst,'w').write(dump(root)+'\n'); print('board edited; copper removed',cut)
