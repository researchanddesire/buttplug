"""CompassMagneticCable: the head of the catalog cable ATTEND US-4P4P-2148002 on the Compass dock face.

The head is ATTEND's pogo block 303C-321018-30-04 (vendor STEP, mech/vendor/attend/) inside an overmold
envelope drawn after the US-4P4P-2148002 drawing: the 21.9 x 5.8 stadium face is the block's own face,
5.8 mm deep overall, a strain relief from the middle of the long side that faces -Z when mated (about
5 mm, tapering 4 -> 2.5 mm), then a 1.3 x 3.2 flat cable stub. The overmold, relief and cable sizes are
APPROXIMATE (read off the drawing; ATTEND gives no overmold model) and marked so in the fit JSON.

Poses (device frame): mated = faces touching at the dock face, pogo pins pressed 0.55 (their tips are clipped
at the face plane in the mated solid); peel = the head rolled 25 deg about the top edge of its face, as a
pull on the cable away from the device lifts its lower edge first.

Run (after rear_cover, magnetic_receptacle and flange_skin):
  QT_QPA_PLATFORM=offscreen <FreeCAD GUI> mech/compass_magnetic_cable.py
Writes mech/CompassMagneticCable.FCStd, mech/CompassMagneticCable.step (mated), mech/CompassMagneticCablePeel.step,
mech/compass-magnetic-cable-fit.json and build/mech/magnetic/mated-review.step; log build/mech/CompassMagneticCable.log.
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import FreeCAD as App, Part
from compass_datums import *

V = App.Vector
NAME = 'CompassMagneticCable'
# ---- parameters (mm); APPROXIMATE ones follow the US-4P4P-2148002 drawing, not a model ----
HEAD_DEPTH = MAGNETIC['cable']['head_depth_mm']        # 5.8 face to back, overall
BACK_EDGE_R = 1.0                                      # overmold back edge round (approximate)
RELIEF_LEN, RELIEF_D0, RELIEF_D1 = 5.0, 4.0, 2.5       # strain relief: length, root and tip diameters (approximate)
CABLE_W, CABLE_T, CABLE_STUB = 3.2, 1.3, 35.0          # flat cable: width along X, thickness along Y, modelled stub
PIN_FREE = MAGNETIC['cable']['pogo_free_protrusion_mm']   # 0.55
PIN_STROKE = MAGNETIC['cable']['pogo_full_stroke_mm']     # 0.6
PEEL_DEG = 25
OVERMOLD = (0.16, 0.16, 0.17)
CABLE_COL = (0.07, 0.07, 0.08)
EPS = 1e-4

if os.path.exists(BUILD + '/' + NAME + '.log'):
    os.remove(BUILD + '/' + NAME + '.log')
OUT = BUILD + '/magnetic'
os.makedirs(OUT, exist_ok=True)


def overlap(a, b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.0
    return a.common(b).Volume


def moved(shape, pl):
    c = shape.copy()
    c.Placement = pl.multiply(c.Placement)
    return c


try:
    # ---- the vendor pogo block, mated ----
    block = Part.Shape(); block.read(CABLE_BLOCK_STEP)
    assert block.isValid() and len(block.Solids) == 1
    block.Placement = cable_mated_placement()
    face_y = RECEPT_FACE_Y
    # Its pins stand proud toward +Y (into the dock face). Mated, they are pressed back flush with the head face:
    # model that by clipping whatever lies beyond the face plane.
    beyond = box_xyz(-10, 30, face_y, face_y + 2, -20, 5)
    tips = block.common(beyond)
    block_pressed = block.cut(beyond)
    tip_y = block.optimalBoundingBox().YMax
    log(NAME, 'block placed, free pin tips at Y', round(tip_y, 3), '=', round(tip_y - face_y, 3), 'proud of the face; tip solids', len(tips.Solids))

    # ---- overmold envelope: the block face's stadium, from behind the block's 1.0 face flange back to HEAD_DEPTH ----
    outline, oy = widest_outline(block, face_y - 0.002, face_y - RECEPT_FLANGE_T + 0.002)
    ob = outline.BoundBox
    face = Part.Face(outline); face.translate(V(0, (face_y - RECEPT_FLANGE_T) - face.BoundBox.YMin, 0))
    shell = face.extrude(V(0, -(HEAD_DEPTH - RECEPT_FLANGE_T), 0))
    back_y = face_y - HEAD_DEPTH
    back_edges = [e for e in shell.Edges if abs(e.BoundBox.YMax - back_y) < 1e-6 and e.BoundBox.YLength < 1e-6]
    shell = shell.makeFillet(BACK_EDGE_R, back_edges)
    mid_y = face_y - HEAD_DEPTH / 2
    cx = (ob.XMin + ob.XMax) / 2
    relief = Part.makeCone(RELIEF_D0 / 2, RELIEF_D1 / 2, RELIEF_LEN + 0.6, V(cx, mid_y, ob.ZMin + 0.6), V(0, 0, -1))
    overmold = shell.fuse(relief).removeSplitter().cut(block)
    # The block's own recesses (between its magnet bosses and pin collars) fill with overmold too; keep them as
    # part of the one moulded body is not possible as separate pockets, so keep the main solid and log the rest.
    pockets = sorted(overmold.Solids, key=lambda so: -so.Volume)
    log(NAME, 'overmold solids', [round(so.Volume, 3) for so in pockets])
    overmold = pockets[0]
    relief_end_z = ob.ZMin - RELIEF_LEN
    cable = box_xyz(cx - CABLE_W / 2, cx + CABLE_W / 2, mid_y - CABLE_T / 2, mid_y + CABLE_T / 2, relief_end_z + 0.3, relief_end_z - CABLE_STUB)
    cable = cable.makeFillet(CABLE_T / 2 - 0.05, [e for e in cable.Edges if e.BoundBox.ZLength > 1])
    assert overmold.isValid() and len(overmold.Solids) == 1, 'overmold %d solids' % len(overmold.Solids)
    log(NAME, 'face outline', [round(v, 3) for v in (ob.XMin, ob.XMax, ob.ZMin, ob.ZMax)], 'at Y', round(oy, 3), '; back Y', round(back_y, 3),
        '; relief Z', round(ob.ZMin, 3), '..', round(relief_end_z, 3), '; cable to Z', round(relief_end_z - CABLE_STUB, 2))

    # ---- the device side it mates with ----
    skin = Part.Shape(); skin.read(MECH + '/FlangeSkin.step')
    rec = Part.Shape(); rec.read(MECH + '/MagneticReceptacle.step')
    cover = Part.Shape(); cover.read(MECH + '/RearCover.step')
    housing = Part.Compound([overmold, relief, cable])          # everything but the pogo block
    head_mated = Part.Compound([overmold, cable, block_pressed])
    head_free = Part.Compound([overmold, cable, block])

    # Dock-face features from the datums (the skin is one solid; these are its domes and arrow).
    rr = SKIN_DOME_R ** 2 / (2 * SKIN_DOME_H) + SKIN_DOME_H / 2      # sphere radius giving a SKIN_DOME_R footprint, SKIN_DOME_H high
    domes = []
    for x, z in SWITCHES:
        sph = Part.makeSphere(rr, V(x, RECEPT_FACE_Y - SKIN_DOME_H + rr, z))
        domes.append(sph.common(box_xyz(x - 5, x + 5, RECEPT_FACE_Y - SKIN_DOME_H, RECEPT_FACE_Y, z - 5, z + 5)))
    x0, x1 = ARROW_SHAFT_X
    arrow_xz = [(x0, -ARROW_SHAFT_HW), (x0, ARROW_SHAFT_HW), (x1, ARROW_SHAFT_HW), (x1, ARROW_HEAD_HW),
                (ARROW_TIP_X, 0.0), (x1, -ARROW_HEAD_HW), (x1, -ARROW_SHAFT_HW)]
    arrow = Part.Face(Part.makePolygon([V(x, RECEPT_FACE_Y, ARROW_Z + z) for x, z in arrow_xz + arrow_xz[:1]])).extrude(V(0, -ARROW_H, 0))

    mated = {
        'head_vs_skin_overlap_mm3': round(overlap(head_mated, skin), 4),
        'head_vs_receptacle_overlap_mm3': round(overlap(head_mated, rec), 4),
        'head_vs_cover_overlap_mm3': round(overlap(head_mated, cover), 4),
        'head_face_to_receptacle_face_gap_mm': round(block_pressed.distToShape(rec)[0], 4),
        'head_to_arrow_mm': round(head_mated.distToShape(arrow)[0], 3),
        'head_to_button_domes_mm': [round(head_mated.distToShape(d)[0], 3) for d in domes],
        'strain_relief_and_cable_to_button_domes_mm': [round(Part.Compound([relief, cable]).distToShape(d)[0], 3) for d in domes],
        'strain_relief_to_skin_mm': round(relief.distToShape(skin)[0], 3),
        'pins': {'free_protrusion_model_mm': round(tip_y - face_y, 3), 'free_protrusion_drawing_mm': PIN_FREE,
                 'compression_when_faces_touch_mm': round(tip_y - face_y, 3), 'full_stroke_mm': PIN_STROKE,
                 'stroke_left_mm': round(PIN_STROKE - (tip_y - face_y), 3),
                 'force_gf_at_0p4': MAGNETIC['cable']['pogo_force_gf_at_0p4']},
    }
    assert mated['head_vs_skin_overlap_mm3'] < 1e-3 and mated['head_vs_receptacle_overlap_mm3'] < 1e-3, mated
    log(NAME, 'mated', json.dumps(mated))

    # ---- straight approach along +Y, aligned ----
    approach = []
    for retreat in (10.0, 5.0, 2.0, 1.0, PIN_FREE + 0.05, PIN_FREE, 0.3, 0.0):
        pl = App.Placement(V(0, -retreat, 0), App.Rotation())
        h = moved(housing, pl); b = moved(block, pl)
        approach.append({'retreat_mm': round(retreat, 3), 'housing_vs_skin_mm3': round(overlap(h, skin), 4),
                         'block_body_vs_receptacle_mm3': round(overlap(moved(block_pressed, pl), rec), 4),
                         'pins_pressed_mm': round(max(0.0, PIN_FREE - retreat), 3),
                         'free_pins_to_targets_gap_mm': round(b.distToShape(rec)[0], 3) if retreat > PIN_FREE + 1e-6 else 0.0})
    assert all(a['housing_vs_skin_mm3'] < 1e-3 and a['block_body_vs_receptacle_mm3'] < 1e-3 for a in approach), approach

    # ---- peel: roll about the top edge of the face (Z max), lower edge leaving first ----
    pivot = V(cx, face_y, ob.ZMax)
    peel = []
    for deg in (0, 1, 2, 5, 10, 15, 20, 25, 30):
        pl = App.Placement(V(), App.Rotation(V(1, 0, 0), -deg), pivot)    # rotation about the X axis through the pivot
        hb = moved(head_free, pl)
        free = moved(block, pl)
        gaps = {}
        for k, (x, z) in RECEPT_PINS.items():
            tip = cyl_y(0.3, face_y - 0.01, face_y + 0.01, x, z)          # probe disc on each target
            gaps[k] = round(free.distToShape(tip)[0], 3)
        peel.append({'angle_deg': deg, 'housing_vs_skin_mm3': round(overlap(moved(housing, pl), skin), 4),
                     'housing_vs_receptacle_mm3': round(overlap(moved(Part.Compound([overmold, cable]), pl), rec), 4),
                     'free_pin_to_own_target_gap_mm': gaps})
    assert all(p['housing_vs_skin_mm3'] < 1e-3 for p in peel), peel

    # ---- reversed head: turned 180 deg about the face normal through the pin-row centre ----
    rev_pl = App.Placement(V(), App.Rotation(V(0, 1, 0), 180), V(RECEPT_PINS['1_VBUS'][0] / 2 + RECEPT_PINS['4_GND'][0] / 2, face_y, RECEPT_PIN_Z))
    rev_housing = moved(Part.Compound([overmold, cable, block_pressed]), rev_pl)
    reversed_note = {
        'what_meets_what': 'turned 180 deg the head lands its N magnet on the receptacle N (X 17.0) and S on S (X 1.0): like poles face to face, the head is pushed off; its pin 1 (VBUS) would sit on receptacle pin 4 (GND) and pin 2 (D-) on pin 3 (D+)',
        'mechanical_key': 'none: both faces are flat stadia, so the reversed head fits geometrically (housing vs skin overlap %.4f mm3); polarity relies on the magnets repelling. The board must survive VBUS on GND/D+ momentarily if a user forces it.' % overlap(rev_housing, skin),
        'cable_exit_when_reversed': 'toward +Z, across the arrow',
    }

    # ---- magnet poles (from the vendor README): cable S on receptacle N ----
    fit = {
        'cable': {k: MAGNETIC['cable'][k] for k in ('mpn', 'head_connector', 'plug', 'length_mm', 'pinout')},
        'sources': {'pogo_block_step': os.path.relpath(CABLE_BLOCK_STEP, MECH), 'receptacle': 'MagneticReceptacle.step', 'skin': 'FlangeSkin.step', 'interface': 'magnetic-interface.json'},
        'head_model': {
            'face_mm': [round(ob.XLength, 3), round(ob.ZLength, 3)], 'face_is': 'the pogo block flange (vendor geometry)',
            'depth_mm': HEAD_DEPTH, 'back_edge_r_mm': BACK_EDGE_R,
            'strain_relief': {'from': 'middle of the long side facing -Z when mated', 'length_mm': RELIEF_LEN, 'diameters_mm': [RELIEF_D0, RELIEF_D1]},
            'flat_cable_mm': {'width_x': CABLE_W, 'thickness_y': CABLE_T, 'modelled_stub': CABLE_STUB},
            'approximate': ['depth_mm (drawing 5.8)', 'back_edge_r_mm', 'strain_relief length and diameters', 'flat_cable_mm', 'overmold outline = block face outline'],
        },
        'mated': mated,
        'approach_aligned': approach,
        'peel_poses': {'pivot': 'top edge of the face (Z %.3f), lower edge leaving first' % ob.ZMax, 'poses': peel},
        'reversed_head': reversed_note,
        'scope': 'Nominal rigid geometry. Magnetic pull, pin force, contact resistance, wear and wet use need bench checks; the overmold is an envelope from the drawing.',
    }

    if App.GuiUp:
        import ImportGui
        doc = App.newDocument(NAME)
        def add(label, shape, colour, diffuse=None):
            o = doc.addObject('Part::Feature', label.replace(' ', ''))
            o.Label = label; o.Shape = Part.Compound([shape])   # a compound keeps a located shape's placement in the STEP
            o.ViewObject.ShapeColor = colour
            if diffuse:
                o.ViewObject.DiffuseColor = diffuse
            return o
        doc.recompute()
        o_block = add('PogoBlock 303C-321018-30-04 pins pressed', block_pressed, ATTEND_COLOURS['housing'], attend_face_colours(block_pressed)[0])
        o_over = add('Overmold (approximate)', overmold, OVERMOLD)
        o_cable = add('Flat cable stub', cable, CABLE_COL)
        head_objs = [o_block, o_over, o_cable]
        doc.recompute()
        doc.saveAs(MECH + '/' + NAME + '.FCStd')
        ImportGui.export(head_objs, MECH + '/' + NAME + '.step')
        # Peel pose: same objects, rolled (free pins on the block).
        pl = App.Placement(V(), App.Rotation(V(1, 0, 0), -PEEL_DEG), pivot)
        peel_objs = [add('PogoBlock peel', moved(block, pl), ATTEND_COLOURS['housing'], attend_face_colours(moved(block, pl))[0]),
                     add('Overmold peel', moved(overmold, pl), OVERMOLD), add('Cable peel', moved(cable, pl), CABLE_COL)]
        ImportGui.export(peel_objs, MECH + '/' + NAME + 'Peel.step')
        # Review scene: skin, receptacle, cover and the mated head.
        review = [add('Skin', skin, (0.42, 0.30, 0.55)), add('Receptacle', rec, ATTEND_COLOURS['housing'], attend_face_colours(rec)[0]),
                  add('Cover', cover, (0.16, 0.16, 0.18))] + head_objs
        ImportGui.export(review, OUT + '/mated-review.step')
        for f in os.listdir(MECH):
            if f.endswith('.FCBak'):
                os.replace(MECH + '/' + f, BUILD + '/' + f)
        fit['outputs'] = [NAME + '.FCStd', NAME + '.step (mated)', NAME + 'Peel.step (%d deg)' % PEEL_DEG]
    with open(MECH + '/compass-magnetic-cable-fit.json', 'w') as f:
        f.write(json.dumps(fit, indent=2) + '\n')
    log(NAME, 'OK')
except Exception:
    import traceback
    log(NAME, 'ERROR', traceback.format_exc())
finally:
    os._exit(0)
