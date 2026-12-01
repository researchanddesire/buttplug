import FreeCAD as A,Part,MeshPart
s=Part.Shape();s.read('mech/MockupHalfA.step');m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.025,AngularDeflection=0.14,Relative=False)
print('BEFORE',m.isSolid(),m.CountFacets,s.Volume,m.Volume,flush=True)
try:
 m.fillupHoles(200)
 m.harmonizeNormals()
 print('AFTER',m.isSolid(),m.hasNonManifolds(),m.countComponents(),m.CountFacets,m.Volume,'delta',m.Volume-s.Volume,flush=True)
except Exception as e: print('ERROR',str(e),flush=True)
