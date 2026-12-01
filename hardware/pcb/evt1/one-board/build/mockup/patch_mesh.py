import FreeCAD as A,Part,MeshPart,Mesh,collections,math
s=Part.Shape();s.read('mech/MockupHalfA.step');m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.025,AngularDeflection=0.14,Relative=False)
p,f=m.Topology
edges=collections.Counter(tuple(sorted(e)) for a,b,c in f for e in [(a,b),(b,c),(c,a)])
remaining={e for e,n in edges.items() if n==1}
adj=collections.defaultdict(set)
for a,b in remaining:adj[a].add(b);adj[b].add(a)
patches=[]
while remaining:
 start=next((v for v in adj if len(adj[v])==4 and any(tuple(sorted((v,b))) in remaining for b in adj[v])),next(iter(remaining))[0])
 loop=[start];v=start
 while True:
  nxt=next(b for b in adj[v] if tuple(sorted((v,b))) in remaining)
  remaining.remove(tuple(sorted((v,nxt))))
  loop.append(nxt);v=nxt
  if v==start:break
 wire=Part.makePolygon([p[v] for v in loop])
 face=Part.Face(wire)
 print('PATCH',len(loop),face.isValid(),face.Area,flush=True)
 patch=Mesh.Mesh(face.tessellate(0.025)); patches.append(patch)
for patch in patches:m.addMesh(patch)
m.removeDuplicatedPoints();m.harmonizeNormals()
print('RESULT',m.isSolid(),m.hasNonManifolds(),m.countComponents(),m.CountFacets,m.Volume,s.Volume,flush=True)
m.write('build/mockup/patched.stl')
