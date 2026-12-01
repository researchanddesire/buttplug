"""Schematic edits for the 3-wire protected pack (P+, P-, internal NTC)."""
import sys, uuid, copy
sys.path.insert(0,'build'); from sx import *
def U(): return atom(str(uuid.uuid4()))
def clone(n): return parse(dump(n))
def props(sym): return {p[1].value:p for p in children(sym,'property')}
def setprop(sym,name,val): props(sym)[name][2]=string(val)
def find_sym(root,ref): return next(s for s in children(root,'symbol') if props(s).get('Reference') and props(s)['Reference'][2].value==ref)
def del_items(root,pred):
    n=len(root); root[:]=[it for it in root if not (isinstance(it,list) and pred(it))]; return n-len(root)
def wire_pts(w): return [(fnum(p[1]),fnum(p[2])) for p in children(child(w,'pts'),'xy')]
def at_of(n): a=child(n,'at'); return (fnum(a[1]),fnum(a[2]))
def near(p,q): return abs(p[0]-q[0])<0.01 and abs(p[1]-q[1])<0.01
# ---------- library: Conn3 ----------
lib=parse(open('PrototypeR0.kicad_sym').read())
if not any(s[1].value=='Conn3' for s in children(lib,'symbol')):
    c4=next(s for s in children(lib,'symbol') if s[1].value=='Conn4'); c3=clone(c4)
    def conn3ify(c3,name):
        c3[1]=string(name)
        for p in children(c3,'property'):
            if p[1].value=='Reference': child(p,'at')[2]=atom(15.24)
            if p[1].value=='Value': child(p,'at')[2]=atom(12.7); p[2]=string('Conn3')
        for sub in children(c3,'symbol'):
            sub[1]=string(sub[1].value.replace('Conn4','Conn3'))
            r=child(sub,'rectangle')
            if r: child(r,'start')[2]=atom(10.16); child(r,'end')[2]=atom(-10.16)
            pins=children(sub,'pin')
            if pins:
                sub[:]=[x for x in sub if not (isinstance(x,list) and tag(x)=='pin')]
                for num,y in (('1',5.08),('2',0),('3',-5.08)):
                    p=clone(pins[0]); child(p,'at')[2]=atom(y); child(p,'name')[1]=string(num); child(p,'number')[1]=string(num); sub.append(p)
        return c3
    lib.append(conn3ify(c3,'Conn3')); open('PrototypeR0.kicad_sym','w').write(dump(lib)+'\n'); print('lib: Conn3 added')
# ---------- sheet 01: J2 -> 3 leads ----------
f='sheets/01-power.kicad_sch'; r=parse(open(f).read()); ls=child(r,'lib_symbols')
if not any(s[1].value=='PrototypeR0:Conn3' for s in children(ls,'symbol')):
    c4=next(s for s in children(ls,'symbol') if s[1].value=='PrototypeR0:Conn4'); c3=clone(c4); conn3ify(c3,'PrototypeR0:Conn3'); ls.append(c3)
j2=find_sym(r,'J2'); child(j2,'lib_id')[1]=string('PrototypeR0:Conn3')
setprop(j2,'Value','PACK_PIGTAIL_3NET_4LAND'); setprop(j2,'Footprint','PackPigtailR35:Pack_Pigtail_3Net_4Land')
setprop(j2,'ReviewNote','Copper-only hand-solder lands for the 3-wire protected pack (EEMB LP502030-PCM-NTC-LD class): 1 PACK_P red, 2 GND black (two lands, power return), 3 PACK_NTC white/yellow (pack internal NTC, referenced to pack negative). Former pad 4 PACK_GUARD removed 2026-11-18. Wire, solder, strain relief and loading qualification required.')
j2[:]=[x for x in j2 if not (isinstance(x,list) and tag(x)=='pin' and x[1].value=='4')]
old_y=[68.58,73.66,78.74,83.82]; new=[('PACK_P',71.12),('GND',76.2),('PACK_NTC',81.28)]
tmpl_w=next(w for w in children(r,'wire') if any(near(p,(203.2,68.58)) for p in wire_pts(w)))
tmpl_l=next(l for l in children(r,'global_label') if near(at_of(l),(203.2,68.58)))
del_items(r,lambda it: tag(it)=='wire' and all(203.19<=p[0]<=208.29 and any(abs(p[1]-y)<0.01 for y in old_y) for p in wire_pts(it)))
del_items(r,lambda it: tag(it)=='global_label' and abs(at_of(it)[0]-203.2)<0.01 and any(abs(at_of(it)[1]-y)<0.01 for y in old_y))
for name,y in new:
    w=clone(tmpl_w); pts=child(w,'pts'); pts[1][1]=atom(208.28); pts[1][2]=atom(y); pts[2][1]=atom(203.2); pts[2][2]=atom(y); child(w,'uuid')[1]=U(); r.append(w)
    l=clone(tmpl_l); l[1]=string(name); child(l,'at')[2]=atom(y); child(l,'uuid')[1]=U()
    for p in children(l,'property'): child(p,'at')[2]=atom(y)
    r.append(l)
open(f,'w').write(dump(r)+'\n'); print('sheet 01: J2 is Conn3 with PACK_P/GND/PACK_NTC')
# ---------- sheet 04: J8 out, R88 from PACK_NTC ----------
f='sheets/04-analog-sensors.kicad_sch'; r=parse(open(f).read())
del_items(r,lambda it: tag(it)=='symbol' and props(it).get('Reference') and props(it)['Reference'][2].value=='J8')
del_items(r,lambda it: tag(it)=='wire' and all(266.69<=p[0]<=271.79 and (abs(p[1]-96.52)<0.01 or abs(p[1]-101.6)<0.01) for p in wire_pts(it)))
del_items(r,lambda it: tag(it)=='global_label' and abs(at_of(it)[0]-266.7)<0.01 and (abs(at_of(it)[1]-96.52)<0.01 or abs(at_of(it)[1]-101.6)<0.01))
for l in children(r,'global_label'):
    if l[1].value=='TIP_EXC_EN' and near(at_of(l),(157.48,144.78)): l[1]=string('PACK_NTC')
r88=find_sym(r,'R88'); setprop(r88,'ReviewNote','Series 10k from the BQ24074 TS node (pack internal NTC) to AIN2; C88 filters. No GPIO excitation on this channel.')
for t in children(r,'text'):
    if t[1].value.startswith('GPIO10 drives'):
        t[1]=string('GPIO10 drives the tip divider only; pulse for settled conversions.\nAIN0 = tip, AIN1 = half excitation, AIN2 = pack NTC via R88 from the BQ24074 TS node, AIN3 = GND.\nTip: R = 10 kΩ × AIN0 / (2 × AIN1 − AIN0) with bracketing reference reads.\nPack: the TS node carries the pack internal NTC (10 k, B 3435 typ.) biased by the charger (INTC 72..78 µA while charging) plus R42 470 k to 3V3.\nR_NTC = AIN2 / (I_TS + (3V3 − AIN2) / 470 k), I_TS = 75 µA while charging (dock present), else 0; AIN2 < ~0.28 V means no charger bias. Use the ±256 mV range off dock.\nHardware charge limits stay on the BQ24074 TS pin (0.3 V hot / 2.1 V cold); R42 shifts the hot trip by about +2 °C.')
open(f,'w').write(dump(r)+'\n'); print('sheet 04: J8 removed, R88 fed from PACK_NTC')
# ---------- sheet 05: guard chain DNP, R42 becomes the weak TS bias ----------
f='sheets/05-charge-guard.kicad_sch'; r=parse(open(f).read())
for ref in ('R43','R44','R45','U8'):
    s=find_sym(r,ref); child(s,'dnp')[1]=atom('yes'); child(s,'in_bom')[1]=atom('no')
r42=find_sym(r,'R42'); setprop(r42,'Value','470k 1%')
pp=props(r42)
if 'Manufacturer Part Number' in pp: pp['Manufacturer Part Number'][2]=string('0402WGF4703TCE')
else: r42.insert(len(r42)-1,[atom('property'),string('Manufacturer Part Number'),string('0402WGF4703TCE'),[atom('at'),atom(40.64),atom(134.62),atom(0)],[atom('effects'),[atom('font'),[atom('size'),atom(1.27),atom(1.27)]],atom('hide')]])
setprop(r42,'ReviewNote','Weak bias of the pack NTC node from 3V3 so the firmware can read pack temperature off dock (about 5 µA). Fit only this value; a 10 k pull-up here would defeat the BQ24074 TS thresholds.')
for l in children(r,'global_label'):
    if l[1].value=='PACK_GUARD' and near(at_of(l),(40.64,144.78)): l[1]=string('PACK_NTC')
t=next(t for t in children(r,'text') if t[1].value.startswith('Body / independent'))
nt=clone(t); nt[1]=string('2026-11-18: 3-wire protected pack with one internal NTC. The second pack NTC (PACK_GUARD) has no sensor: U8, R43, R44, R45 are DNP and the window comparator is out of the charge-permission chain (U9 and JP1 remain). To revive it, re-value R43/R44/R45 for the BQ24074 TS node (75 µA bias) and fit without a 10 k pull-up.'); child(nt,'at')[1]=atom(15.24); child(nt,'at')[2]=atom(22.86); child(nt,'uuid')[1]=U(); r.append(nt)
open(f,'w').write(dump(r)+'\n'); print('sheet 05: guard DNP, R42 = 470k to PACK_NTC')
# ---------- sheet 11: TH1 = pack internal NTC, TH2 gone ----------
f='sheets/11-remote-pack-guards.kicad_sch'; r=parse(open(f).read())
del_items(r,lambda it: tag(it)=='symbol' and props(it).get('Reference') and props(it)['Reference'][2].value=='TH2')
del_items(r,lambda it: tag(it)=='wire' and all(abs(p[0]-238.76)<0.01 for p in wire_pts(it)))
del_items(r,lambda it: tag(it)=='global_label' and abs(at_of(it)[0]-238.76)<0.01)
th1=find_sym(r,'TH1'); child(th1,'in_bom')[1]=atom('no'); setprop(th1,'Value','Pack internal NTC 10k (B 3435 typ.)'); setprop(th1,'Datasheet','EEMB LP502030-PCM-NTC-LD (confirm R25 and B from the chosen pack)')
setprop(th1,'ReviewNote','Inside the protected pack; white/yellow lead to J2 pin 3, referenced to the pack negative. Not a separate BOM line.')
for t in children(r,'text'):
    if t[1].value.startswith('Cell-coupled'): t[1]=string('Pack internal NTC (3-wire protected pack) / no separate cell-mounted sensors since 2026-11-18. No fabrication or operating release.')
open(f,'w').write(dump(r)+'\n'); print('sheet 11: TH2 removed, TH1 is the pack NTC')
# ---------- root: drop sheet 12, rename sheet 11 ----------
f='compass-one-board.kicad_sch'; r=parse(open(f).read())
n=del_items(r,lambda it: tag(it)=='sheet' and any(p[1].value=='Sheetfile' and p[2].value=='sheets/12-remote-pack-monitor.kicad_sch' for p in children(it,'property')))
for s in children(r,'sheet'):
    for p in children(s,'property'):
        if p[1].value=='Sheetname' and p[2].value.startswith('Pack hardware thermistors'): p[2]=string('Pack NTC / inside the protected pack')
open(f,'w').write(dump(r)+'\n'); print('root: sheet 12 removed',n)
