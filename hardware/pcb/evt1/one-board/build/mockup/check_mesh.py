import FreeCAD as A, Part, Mesh, MeshPart, collections, math
s=Part.Shape(); s.read('mech/MockupHalfA.step')
m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.025,AngularDeflection=0.14,Relative=False)
print('DOCS',m.removeDuplicatedPoints.__doc__,m.harmonizeNormals.__doc__,m.fixDegenerations.__doc__,m.fillupHoles.__doc__)
p,f=m.Topology
edges=collections.Counter(tuple(sorted(e)) for a,b,c in f for e in [(a,b),(b,c),(c,a)])
open_e=[e for e,n in edges.items() if n==1]
print('OPEN',len(open_e),'bad',sum(n>2 for n in edges.values()))
for a,b in open_e[:12]: print([list(p[i]) for i in [a,b]])
m.removeDuplicatedPoints();m.removeDuplicatedFacets();m.harmonizeNormals()
print('AFTER',m.isSolid(),m.hasNonManifolds(),m.countComponents())
