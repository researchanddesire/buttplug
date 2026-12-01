import FreeCAD as A,Part,MeshPart,collections,math
s=Part.Shape();s.read('mech/MockupHalfA.step');m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.025,AngularDeflection=0.14,Relative=False)
p,f=m.Topology
edges=collections.Counter(tuple(sorted(e)) for a,b,c in f for e in [(a,b),(b,c),(c,a)])
adj=collections.defaultdict(set)
for (a,b),n in edges.items():
 if n==1:adj[a].add(b);adj[b].add(a)
seen=set()
for start in adj:
 if start in seen:continue
 todo=[start];cc=set()
 while todo:
  v=todo.pop()
  if v in cc:continue
  cc.add(v);todo.extend(adj[v]-cc)
 seen|=cc
 print('LOOP',len(cc),[(min(p[v][k] for v in cc),max(p[v][k] for v in cc)) for k in range(3)],flush=True)
 print('DEGREES',dict(collections.Counter(len(adj[v]) for v in cc)),flush=True)
try:
 m.removeDuplicatedPoints(0.025)
 print('REMOVEARG',m.isSolid(),flush=True)
except Exception as e: print('ERROR',str(e),flush=True)
