import FreeCAD as A,Part,MeshPart,Mesh
s=Part.Shape();s.read('mech/MockupHalfA.step')
for mode in ['tessellate','maxlength']:
 try:
  if mode=='tessellate': m=Mesh.Mesh(s.cleaned().tessellate(0.025))
  else: m=MeshPart.meshFromShape(Shape=s.cleaned(),MaxLength=1.0)
  print('RESULT',mode,m.isSolid(),m.hasNonManifolds(),m.CountFacets,flush=True)
 except Exception as e: print('ERR',mode,str(e),flush=True)
