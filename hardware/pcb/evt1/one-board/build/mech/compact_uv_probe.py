import FreeCAD as App
import Part
from pathlib import Path
s = Part.read(str(Path("../dock-uv/base/pcb/dock-uv-base.step").resolve()))
with Path("build/mech/compact-uv-solid-bounds.txt").open("w") as out:
    for i, so in enumerate(s.Solids):
        b = so.optimalBoundingBox(False,False)
        if b.XMin >= -44 and b.XMax <= -40 and b.YMin >= 92 and b.YMax <= 96 and b.ZMax >= 0.98:
            print(i,b, "volume", round(so.Volume, 4), file=out)
