"""Installed-height model of the BAT WIRELESS BW0041BG-L2.5W1.0H1.5 spring contact (CT1-CT4).
Run: freecadcmd BAT_BW0041BG_installed.py  (writes BAT_BW0041BG_installed.step beside this file)
"""
import FreeCAD as App, Part, math, os
T = 0.1        # strip thickness (SUS301 0.10)
W = 0.9        # arm width (base is 1.0)
H = 0.855      # apex top as installed: carrier bottom is 0.948 over the nominal F.Cu face and KiCad places models 0.085 above it, so the model touches the carrier
def strip(p0, p1, t=T, w=W):
    """A flat strip of thickness t between XZ points p0 -> p1 (centre line), width w along Y."""
    (x0, z0), (x1, z1) = p0, p1
    L = math.hypot(x1 - x0, z1 - z0)
    b = Part.makeBox(L, w, t, App.Vector(0, -w / 2, -t / 2))
    ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
    b.rotate(App.Vector(0, 0, 0), App.Vector(0, -1, 0), ang)   # rotate in XZ (about -Y so +ang lifts +Z)
    b.translate(App.Vector(x0, 0, z0))
    return b
base = Part.makeBox(2.5, 1.0, T, App.Vector(-1.25, -0.5, 0))
fold = strip((1.2, 0.05), (1.2, 0.72))
arm = strip((1.2, 0.72), (-0.62, H - T / 2 - 0.02))
apex = Part.makeCylinder(T * 1.0, W, App.Vector(-0.7, -W / 2, H - T), App.Vector(0, 1, 0))
tip = strip((-0.78, H - T / 2 - 0.02), (-1.05, 0.62))
s = base.fuse([fold, arm, apex, tip]).removeSplitter()
b = s.BoundBox
print('bbox', [round(v, 3) for v in (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)], 'valid', s.isValid())
s.exportStep(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'BAT_BW0041BG_installed.step'))
