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

HOUSING = ATTEND_COLOURS['housing']
FR4 = (0.12, 0.42, 0.22)

name = 'MagneticReceptacle'
if os.path.exists(BUILD + '/' + name + '.log'):
    os.remove(BUILD + '/' + name + '.log')
try:
    doc = App.newDocument(name)
    rec = receptacle_shape()
    assert rec.isValid() and len(rec.Solids) == 1
    obj = doc.addObject('Part::Feature', name)
    obj.Shape = Part.Compound([rec])     # the compound keeps the vendor solid's rigid location in the STEP (a bare located shape lost it)
    obj.Label = 'ATTEND 303C-C4115-30-04 receptacle'
    doc.recompute()
    colours, counts = attend_face_colours(obj.Shape)
    if obj.ViewObject is not None:
        obj.ViewObject.ShapeColor = HOUSING
        obj.ViewObject.DiffuseColor = colours
    doc.saveAs(MECH + '/' + name + '.FCStd')
    try:
        import ImportGui
        ImportGui.export([obj], MECH + '/' + name + '.step')
    except ImportError:
        obj.Shape.exportStep(MECH + '/' + name + '.step')
    back = Part.Shape(); back.read(MECH + '/' + name + '.step')
    assert abs(back.BoundBox.YMin - rec.BoundBox.YMin) < 1e-3 and abs(back.Volume - rec.Volume) < 1e-3, 'STEP lost the placement'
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
