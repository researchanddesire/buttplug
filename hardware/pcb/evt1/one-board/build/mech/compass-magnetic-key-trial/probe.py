import FreeCAD as A, Part
from pathlib import Path
import traceback,os
p=Path.cwd()
f=open(p/'build/mech/compass-magnetic-key-trial/probe.log','w')
try:
 d=A.openDocument(str(p/'mech/CompassMagneticCable.FCStd'))
 for o in d.Objects:
  if hasattr(o,'Shape'):
   print(o.Name,o.Label,len(o.Shape.Solids),o.Shape.BoundBox,file=f)
 def outer(shape,x,z):
  edges=Part.makeLine(A.Vector(x,-38,z),A.Vector(x,-15,z)).common(shape).Edges
  return [(e.BoundBox.YMin,e.BoundBox.YMax) for e in edges]
 s=d.FlangeSkin.Shape
 print('skin outer y intervals:',file=f)
 for z in [-21,-20,-19,-18,-16.5,-16,-15,-14,-13,-12,-11,-10,-8,-6,-4,-2,0,2,4,6,8,9,10,11,12,13,14]:
  print(z,[outer(s,x,z) for x in [-30,-26,-18,-14,-11.5,-9,0,5,10,14,16.5,18,20,22,23,24,25,26,27,29,30]],file=f)
except Exception: traceback.print_exc(file=f)
f.close()
os._exit(0)
