import FreeCAD as App, json
p='/Users/lucianchapar/Backplane/buttplug-compass/hardware/cad/manufacturing-layout/one-board-evt1/Compact J3 and J8 rework.FCStd'
d=App.openDocument(p)
rows=[]
for o in d.Objects:
    if not hasattr(o,'Shape') or o.Shape.isNull(): continue
    # skip objects that are inputs to others (construction)
    if o.InList and any(getattr(i,'TypeId','').startswith('Part::') and i.TypeId not in ('Part::Feature',) for i in o.InList): continue
    b=o.Shape.BoundBox
    if b.DiagonalLength<0.5: continue
    rows.append((o.Label,o.TypeId,[round(v,2) for v in (b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax)]))
rows.sort(key=lambda r:-((r[2][3]-r[2][0])*(r[2][4]-r[2][1])*(r[2][5]-r[2][2])))
for r in rows[:60]: print(r)
print('groups:',[(g.Label,len(g.Group)) for g in d.Objects if g.TypeId=='App::DocumentObjectGroup'])
