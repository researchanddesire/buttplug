import FreeCAD as App, Part
X, Y, Z = 2.5, 3.0, 1.0
out = '/Users/lucianchapar/Backplane/buttplug-compass/hardware/pcb/evt1/one-board/3dmodels/TPS63070_RNM0015A_2.5x3mm.step'
box = Part.makeBox(X, Y, Z, App.Vector(-X/2, -Y/2, 0))
assert box.isValid()
box.exportStep(out)
print('wrote', out)
