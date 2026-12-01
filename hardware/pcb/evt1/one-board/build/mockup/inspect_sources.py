import FreeCAD as A, Part, os, json
base='/Users/lucianchapar/Backplane/buttplug-compass/hardware/pcb/evt1/one-board/mech'
out={}
for n in ['MetalBody','MotorThermistorCap','FlangeSkin','RearCover']:
 s=Part.Shape(); s.read(base+'/'+n+'.step'); b=s.BoundBox
 out[n]={'valid':s.isValid(),'solids':len(s.Solids),'shells':len(s.Shells),'bbox':[b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax],'volume':s.Volume}
print(json.dumps(out,indent=2))
print('DONE')
