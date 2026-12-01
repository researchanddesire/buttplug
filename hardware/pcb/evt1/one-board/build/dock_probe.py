import FreeCAD as App
from pathlib import Path
d=App.openDocument(str(Path('mech/compass-device.FCStd').resolve()))
with open('build/dock_probe.txt','w') as out:
    for obj in d.RootObjects:
        if hasattr(obj,'Shape'):
            try:
                print(obj.Name,obj.Label,obj.Shape.optimalBoundingBox(False,False),file=out)
            except Exception as exc:
                print(obj.Name,obj.Label,exc,file=out)
    for obj in d.getObjectsByLabel('PCB')[0].Group:
        if obj.Label.startswith('MillMax194'):
            print(obj.Name,obj.Label,obj.Shape.optimalBoundingBox(False,False),file=out)
