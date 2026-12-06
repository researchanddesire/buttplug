"""MagneticReceptacle and ContactCarrier: the device side of the magnetic charging cable.

MagneticReceptacle: ATTEND 303C-C4115-30-04 (vendor STEP, mech/vendor/attend/), placed rigidly in the
device frame by compass_datums.receptacle_placement(): face flush with the dock face at Y -25.9, pin row
along X at Z -7.5, N magnet / pin 1 (VBUS) / peg toward +X. Housing black, targets and tails gold, the two
N48 magnets nickel (face colours on the one vendor solid; the geometry is untouched).

ContactCarrier: envelope of the 0.8 mm FR4 carrier soldered to the receptacle's four tails (outline,
corner radius and the four drill holes from mech/magnetic-interface.json). The real board STEP will come
from KiCad (boards/compass-contact-carrier).

Run:  QT_QPA_PLATFORM=offscreen <FreeCAD GUI> mech/magnetic_receptacle.py
Writes mech/MagneticReceptacle.FCStd/.step, mech/ContactCarrier.FCStd/.step; log build/mech/MagneticReceptacle.log.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App, Part
from compass_datums import *

HOUSING = (0.10, 0.10, 0.11)
GOLD = (0.85, 0.68, 0.25)
NICKEL = (0.70, 0.72, 0.75)
FR4 = (0.12, 0.42, 0.22)
GOLD_R = 0.95          # faces whose centre lies within this of a pin axis: target, pin, collar, tail
MAGNET_R = 1.75        # faces whose centre lies within this of a magnet axis: the magnet (its face in the flange and its Ø3.3 back)

name = 'MagneticReceptacle'
if os.path.exists(BUILD + '/' + name + '.log'):
    os.remove(BUILD + '/' + name + '.log')
try:
    doc = App.newDocument(name)
    rec = receptacle_shape()
    assert rec.isValid() and len(rec.Solids) == 1
    obj = doc.addObject('Part::Feature', name)
    obj.Shape = rec
    obj.Label = 'ATTEND 303C-C4115-30-04 receptacle'
    doc.recompute()
    colours, counts = [], {'gold': 0, 'magnet': 0, 'housing': 0}
    for f in obj.Shape.Faces:
        c = f.CenterOfMass
        span = max(f.BoundBox.XLength, f.BoundBox.ZLength)
        if span < 2.0 and any(math.hypot(c.x - x, c.z - z) < GOLD_R for x, z in RECEPT_PINS.values()):
            colours.append(GOLD); counts['gold'] += 1
        elif span < 3.4 and any(math.hypot(c.x - x, c.z - z) < MAGNET_R for x, z in RECEPT_MAGNETS.values()):
            colours.append(NICKEL); counts['magnet'] += 1
        else:
            colours.append(HOUSING); counts['housing'] += 1
    if obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = HOUSING
        obj.ViewObject.DiffuseColor = colours
    doc.saveAs(MECH + '/' + name + '.FCStd')
    try:
        import ImportGui
        ImportGui.export([obj], MECH + '/' + name + '.step')
    except ImportError:
        obj.Shape.exportStep(MECH + '/' + name + '.step')
    b = rec.optimalBoundingBox()
    log(name, 'placed bbox', [round(v, 3) for v in (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)], 'face colours', counts)

    # Contact carrier envelope: FR4 slab, top on the pin collars, four Ø0.7 holes for the tails.
    doc2 = App.newDocument('ContactCarrier')
    hx, hz = (CARRIER_X[1] - CARRIER_X[0]) / 2, (CARRIER_Z[1] - CARRIER_Z[0]) / 2
    slab = rounded_slab(hx, hz, CARRIER_R, CARRIER_TOP_Y, CARRIER_BOTTOM_Y, cx=sum(CARRIER_X) / 2, cz=sum(CARRIER_Z) / 2)
    for x, z in RECEPT_PINS.values():
        slab = slab.cut(cyl_y(CARRIER_DRILL / 2, CARRIER_TOP_Y - 0.1, CARRIER_BOTTOM_Y + 0.1, x, z))
    slab = slab.removeSplitter()
    finish(doc2, 'ContactCarrier', slab, FR4)
    over = slab.common(rec).Volume
    px, pz = RECEPT_PEG_XZ
    log(name, 'carrier vs receptacle overlap', round(over, 4), 'mm3; peg to carrier +X end', round(px - 0.25 - CARRIER_X[1], 3),
        '; magnet bosses to carrier ends', [round(CARRIER_X[0] - (RECEPT_MAGNETS['S'][0] + 1.65), 3), round(RECEPT_MAGNETS['N'][0] - 1.65 - CARRIER_X[1], 3)],
        '; tails past the carrier bottom', round(RECEPT_TAIL_END_Y - CARRIER_BOTTOM_Y, 3))
    assert over < 1e-3, 'carrier overlaps the receptacle'
    for f in os.listdir(MECH):
        if f.endswith('.FCBak'):
            os.replace(MECH + '/' + f, BUILD + '/' + f)
    log(name, 'OK')
except Exception:
    import traceback
    log(name, 'ERROR', traceback.format_exc())
finally:
    os._exit(0)
