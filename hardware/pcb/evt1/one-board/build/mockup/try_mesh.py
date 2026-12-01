import FreeCAD as A,Part,MeshPart,collections
s=Part.Shape();s.read('mech/MockupHalfA.step')
for mode in ['tolerance','sew','fix']:
 t=s.copy()
 if mode=='tolerance':t.fixTolerance(1e-4)
 elif mode=='sew':t.sewShape()
 else: t.fix(1e-5,1e-5,0.01)
 m=MeshPart.meshFromShape(Shape=t,LinearDeflection=0.025,AngularDeflection=0.14,Relative=False)
 p,f=m.Topology
 edges=collections.Counter(tuple(sorted(e)) for a,b,c in f for e in [(a,b),(b,c),(c,a)])
 print('RESULT',mode,t.isValid(),m.isSolid(),sum(n==1 for n in edges.values()),m.CountFacets,flush=True)
