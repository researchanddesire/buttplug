import FreeCAD as App, Part, json
ML='/Users/lucianchapar/Backplane/buttplug-compass/hardware/cad/manufacturing-layout/'
out={}
for n in ['MetalBody','MotorThermistorCap','FlangeTray','RearCover','ThinRearNut']:
    s=Part.Shape(); s.read(ML+n+'.step'); b=s.BoundBox
    out[n]=dict(solids=len(s.Solids),valid=s.isValid(),vol_cm3=round(s.Volume/1000,2),bbox=[round(v,2) for v in (b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax)])
s=Part.Shape(); s.read('build/step/compass-one-board-full.step')
sol=s.Solids
# board = solid with largest XY footprint area
def xyarea(o):
    b=o.BoundBox; return b.XLength*b.YLength
board=max(sol,key=xyarea); bb=board.BoundBox
out['pcb']=dict(solids=len(sol),board_bbox=[round(v,3) for v in (bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax)])
zt=bb.ZMax; zb=bb.ZMin
top=[];bot=[]
for o in sol:
    if o is board: continue
    b=o.BoundBox
    if b.ZMax<=zt+0.01 and b.ZMin>=zb-0.01: continue  # tracks/pads
    c=(b.ZMin+b.ZMax)/2
    rec=[round(b.XMin,2),round(b.YMin,2),round(b.XMax,2),round(b.YMax,2),round(b.ZMax-zt,2) if c>zt else round(zb-b.ZMin,2)]
    (top if c>zt else bot).append(rec)
top.sort(key=lambda r:-r[4]); bot.sort(key=lambda r:-r[4])
out['top_max_h']=top[0][4] if top else 0; out['bot_max_h']=bot[0][4] if bot else 0
out['top_tall']=top[:14]; out['bot_tall']=bot[:14]
out['n_top']=len(top); out['n_bot']=len(bot)
open('build/mech_probe.json','w').write(json.dumps(out,indent=1))
print(json.dumps(out,indent=1))
