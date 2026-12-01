import FreeCAD as A,Part,MeshPart
s=Part.Shape();s.read('build/mockup/MockupExterior.brep')
y=-21.6;d=0.1
wa=s.slice(A.Vector(0,1,0),y-d);wb=s.slice(A.Vector(0,1,0),y+d)
print('SLICES',len(wa),len(wb),[w.isClosed() for w in wa+wb],flush=True)
bridge=Part.makeLoft([wa[0],wb[0]],True,True)
lo=s.common(Part.makeBox(200,200+y-d,200,A.Vector(-100,-200,-100)))
hi=s.common(Part.makeBox(200,200,200,A.Vector(-100,y+d,-100)))
t=lo.fuse(bridge,1e-5).fuse(hi,1e-5).removeSplitter()
print('SOLID',t.isValid(),len(t.Solids),'volume_delta',t.Volume-s.Volume,flush=True)
t=t.common(Part.makeBox(200,300,100,A.Vector(-100,-100,0)))
m=MeshPart.meshFromShape(Shape=t,LinearDeflection=0.025,AngularDeflection=0.14,Relative=False)
print('MESH',m.isSolid(),m.hasNonManifolds(),m.countComponents(),m.CountFacets,flush=True)
t.exportBrep('build/mockup/bridged.brep')
