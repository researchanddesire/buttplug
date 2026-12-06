"""Compass EVT1 device assembly: turned metal body and nose cap, thin rear nut,
flange tray, rear cover, the two button plungers, silicone skin reference, the magnetic
cable receptacle with its contact carrier and the placed one-board PCB.
Checks hard-part interference and the connector withdrawal space, exports one
coloured STEP and writes mech/device-fit.json.

Run:  QT_QPA_PLATFORM=offscreen /Applications/FreeCAD.app/Contents/MacOS/FreeCAD mech/device_assembly.py
Needs mech/MagneticReceptacle.step, mech/ContactCarrier.step, mech/CompassMagneticCable.step, mech/FlangeTray.step, mech/RearCover.step, mech/ButtonPlunger.step, mech/FlangeSkin.step, mech/Internals.step, mech/compass-one-board.step.
"""
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd())
import FreeCAD as App, Part
from compass_datums import *

name = 'compass-device'
PARTS = [  # label, file, colour (None keeps the STEP's colours), placement matrix
    ('MetalBody', METAL + '/MetalBody.step', (0.76, 0.77, 0.79), None),
    ('MotorThermistorCap', METAL + '/MotorThermistorCap.step', (0.76, 0.77, 0.79), None),
    ('CapFaceSeal', MECH + '/CapFaceSeal.FCStd', (0.065, 0.070, 0.080), 'seal'),
    ('ThinRearNut', METAL + '/ThinRearNut.step', (0.55, 0.56, 0.58), None),
    ('FlangeTray', MECH + '/FlangeTray.step', (0.16, 0.16, 0.18), None),
    ('RearCover', MECH + '/RearCover.step', (0.16, 0.16, 0.18), None),
    ('FlangeSkin', MECH + '/FlangeSkin.step', (0.42, 0.30, 0.55), None),
    ('ButtonSW1', MECH + '/ButtonPlunger.step', (0.82, 0.82, 0.80), None),
    ('ButtonSW2', MECH + '/ButtonPlunger.step', (0.82, 0.82, 0.80), 'sw2'),   # same part, moved to SW2
    ('MagneticReceptacle', MECH + '/MagneticReceptacle.step', None, None),   # ATTEND 303C-C4115-30-04, placed in the STEP
    ('ContactCarrier', MECH + '/ContactCarrier.step', (0.12, 0.42, 0.22), None),
    ('PCB', MECH + '/compass-one-board.step', None, 'pcb'),
    ('InternalCradle', MECH + '/InternalCradle.FCStd', (0.90, 0.45, 0.12), 'native'),
    ('CradleWireGuide', MECH + '/CradleWireGuide.FCStd', (0.95, 0.69, 0.22), 'native'),
    ('Internals', MECH + '/Internals.step', None, None),   # pack, NTCs, motor, tip sensor, wires (coloured in the STEP)
]
if os.path.exists(BUILD + '/' + name + '.log'):
    os.remove(BUILD + '/' + name + '.log')
exit_code = 0
# TEMPORARY (2026-12-06): until the board STEP is re-exported with the BW0041BG springs, it still carries the
# retired 6 mm-pitch Mill-Max targets at Z -7.5, X 2/8/14/20, 3.13 tall: they would sit inside the receptacle.
# Solids matching them are dropped and listed in device-fit.json under 'temporary_filtered_board_solids'.
OLD_TARGETS = []
def old_target(so):
    b = so.BoundBox
    cx, cz = (b.XMin + b.XMax) / 2, (b.ZMin + b.ZMax) / 2
    return (b.YMin < BOARD_F_Y - 2.5 and b.YMax <= BOARD_F_Y + 0.05 and abs(cz + 7.5) < 0.3
            and any(abs(cx - x) < 0.3 for x in (2.0, 8.0, 14.0, 20.0)) and b.XLength < 4.0)
try:
    App.ParamGet("User parameter:BaseApp/Preferences/Mod/Import").SetInt("ImportMode", 0)
    import ImportGui
    doc = App.newDocument('CompassDevice')
    roots = []
    shapes = {}
    native_links = []
    for label, path, color, place in PARTS:
        if place in ('seal', 'native'):
            # Keep this new part linked to its editable native sketch/revolution.
            seal_doc = App.openDocument(path)
            App.setActiveDocument(doc.Name)
            source = seal_doc.getObject(label)
            assert source.Shape.isValid() and len(source.Shape.Solids) == 1
            native_links.append((label, source))
            shapes[label] = source.Shape.copy()
            log(name, 'linked', label, path)
            continue
        before = set(o.Name for o in doc.Objects)
        ImportGui.insert(path, doc.Name)
        doc.recompute()
        new = [o for o in doc.Objects if o.Name not in before]
        part_roots = [o for o in new if not o.InList]
        if place == 'pcb':
            m = pcb_matrix()
        elif place == 'sw2':
            m = App.Matrix(); m.move(App.Vector(SWITCHES[1][0] - SWITCHES[0][0], 0, SWITCHES[1][1] - SWITCHES[0][1]))
        else:
            m = App.Matrix()
        for r in part_roots:
            r.Placement = App.Placement(m).multiply(r.Placement)
            r.Label = label if len(part_roots) == 1 else label + '_' + r.Name
        if place == 'pcb':   # TEMPORARY, see OLD_TARGETS: drop the retired Mill-Max targets if the board STEP still has them
            doc.recompute()
            for o in list(new):
                if o.TypeId == 'Part::Feature' and not o.Shape.isNull() and len(o.Shape.Solids) == 1:
                    g = o.Shape.copy(); g.Placement = o.getGlobalPlacement()
                    if old_target(g):
                        new.remove(o); doc.removeObject(o.Name)
        if color is not None:
            for o in new:
                if hasattr(o, 'Shape') and o.ViewObject is not None:
                    o.ViewObject.ShapeColor = color
        roots += part_roots
        sh = Part.Shape(); sh.read(path)
        if place in ('pcb', 'sw2'):
            sh = sh.transformShape(m, True) or sh
        if place == 'pcb':
            keep = [so for so in sh.Solids if not old_target(so)]
            OLD_TARGETS.extend(so.BoundBox for so in sh.Solids if old_target(so))
            sh = Part.Compound(keep)
        shapes[label] = sh
        log(name, 'inserted', label, 'roots', len(part_roots), 'objects', len(new), 'solids', len(sh.Solids))
    doc.recompute()
    # External links require a saved owner document. Save the complete imported
    # assembly first, then save the linked-seal milestone before exporting.
    doc.saveAs(MECH + '/' + name + '.FCStd')
    for label, source in native_links:
        link = doc.addObject('App::Link', label)
        link.setLink(source)
        link.Label = label
        roots.append(link)
    doc.recompute()
    doc.save()

    # PCB board solid and parts after placement
    pcb = shapes['PCB']
    board = max(pcb.Solids, key=lambda s: s.BoundBox.XLength * s.BoundBox.ZLength)
    bb = board.BoundBox
    log(name, 'placed board bbox', [round(v, 2) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax)])

    def magnetic_checks():
        """Receptacle, carrier, springs and the mated cable head (mech/magnetic-interface.json is the contract)."""
        import math
        rec, car, cov, skin = shapes['MagneticReceptacle'], shapes['ContactCarrier'], shapes['RearCover'], shapes['FlangeSkin']
        def plane_faces(sh, y, normal_sign):
            out = []
            for f in sh.Faces:
                b = f.BoundBox
                if b.YLength < 1e-6 and abs(b.YMin - y) < 0.01 and f.Surface.__class__.__name__ == 'Plane':
                    n = f.normalAt(*f.Surface.parameter(f.CenterOfMass))
                    if n.y * normal_sign > 0.99:
                        out.append(f)
            return out
        # Flushness: the receptacle's face plane against the skin's dock face around it.
        rec_face = max((f for f in rec.Faces if f.Surface.__class__.__name__ == 'Plane' and f.BoundBox.YLength < 1e-6), key=lambda f: f.Area)
        skin_face = max((f for f in skin.Faces if f.Surface.__class__.__name__ == 'Plane' and f.BoundBox.YLength < 1e-6), key=lambda f: f.Area)
        flush = rec_face.BoundBox.YMin - skin_face.BoundBox.YMin
        # Land under the flange: contact area between the cover's land top and the flange underside, and the gap.
        land_top = plane_faces(cov, RECEPT_FLANGE_UNDER_Y, -1)
        flange_under = plane_faces(rec, RECEPT_FLANGE_UNDER_Y, +1)
        def onto(f, y):                      # the vendor flange underside sits 0.0016 off the nominal plane: compare in one plane
            g = f.copy(); g.translate(App.Vector(0, y - f.BoundBox.YMin, 0)); return g
        bearing = sum(a.common(onto(b, a.BoundBox.YMin)).Area for a in land_top for b in flange_under)
        flange_area = sum(f.Area for f in flange_under)
        walls = json.load(open(BUILD + '/RearCover-walls.json'))
        # Springs: the board's solids under the carrier footprint above F.Cu.
        fcu_parts = [so for so in pcb.Solids if so.BoundBox.YMax <= BOARD_F_Y + 0.05 and so.BoundBox.YMin < BOARD_F_Y - 0.01]
        springs = []
        for ref, (x, z) in SPRING_BASES.items():
            near = [so for so in fcu_parts if so.BoundBox.isInside(App.Vector(x, so.BoundBox.Center.y, z))]
            row = {'ref': ref, 'base_xz': [x, z], 'model_found': bool(near)}
            if near:
                sp = Part.Compound(near); b = sp.BoundBox
                row.update(height_above_fcu_mm=round(BOARD_F_Y - b.YMin, 3), gap_to_carrier_mm=round(sp.distToShape(car)[0], 4),
                           overlap_with_carrier_mm3=round(common_volume(sp, car), 4))
            springs.append(row)
        # The nearest F.Cu parts to the receptacle (tails, magnets, peg) and the carrier, other than the springs.
        spring_ids = set()
        for ref, (x, z) in SPRING_BASES.items():
            for i, so in enumerate(fcu_parts):
                if so.BoundBox.isInside(App.Vector(x, so.BoundBox.Center.y, z)):
                    spring_ids.add(i)
        others = Part.Compound([so for i, so in enumerate(fcu_parts) if i not in spring_ids]) if len(fcu_parts) > len(spring_ids) else None
        def nearest(sh):
            if others is None:
                return None
            d, pts, _ = sh.distToShape(others)
            return {'gap_mm': round(d, 3), 'at_xyz': [round(v, 2) for v in pts[0][1]]}
        magnets = Part.Compound([cyl_y(RECEPT_MAGNET_D / 2 + 0.15, RECEPT_FLANGE_UNDER_Y, RECEPT_TAIL_END_Y, x, z) for x, z in RECEPT_MAGNETS.values()])
        recb = rec.BoundBox
        # Mated cable head (CompassMagneticCable.step, mated pose) against everything hard and the skin.
        head = Part.Shape(); head.read(MECH + '/CompassMagneticCable.step')
        head_hits = {k: round(common_volume(head, shapes[k]), 4) for k in ('FlangeSkin', 'RearCover', 'MagneticReceptacle', 'ButtonSW1', 'ButtonSW2', 'FlangeTray')}
        cable_fit = json.load(open(MECH + '/compass-magnetic-cable-fit.json'))
        # Dipole estimate of the receptacle magnets at the magnetometer (U81), and with the cable's magnets added.
        MU0_4PI, BR = 1e-7, 1.38                       # N48 Br 1.37..1.42 T
        mag_len = 3.0
        vol = math.pi * (RECEPT_MAGNET_D / 2e3) ** 2 * (mag_len / 1e3)
        mom = BR * vol / (4 * math.pi * 1e-7)          # A m^2
        cy = RECEPT_TAIL_END_Y - mag_len / 2
        u81 = (-18.5, -21.0, 7.8)
        def field(dipoles):
            B = [0.0, 0.0, 0.0]
            for (px, py, pz), (mx, my, mz) in dipoles:
                r = [(u81[0] - px) / 1e3, (u81[1] - py) / 1e3, (u81[2] - pz) / 1e3]
                d = math.sqrt(sum(c * c for c in r)); rh = [c / d for c in r]
                mdr = mx * rh[0] + my * rh[1] + mz * rh[2]
                for i, mi in enumerate((mx, my, mz)):
                    B[i] += MU0_4PI * (3 * mdr * rh[i] - mi) / d ** 3
            return [round(b * 1e6, 2) for b in B], round(math.sqrt(sum(b * b for b in B)) * 1e6, 2)
        rec_dip = [((RECEPT_MAGNETS['N'][0], cy, RECEPT_PIN_Z), (0, -mom, 0)), ((RECEPT_MAGNETS['S'][0], cy, RECEPT_PIN_Z), (0, mom, 0))]
        cable_cy = 2 * RECEPT_FACE_Y - cy                  # the pogo block's magnets mirror the receptacle's about the face
        cab_dip = [((RECEPT_MAGNETS['N'][0], cable_cy, RECEPT_PIN_Z), (0, -mom, 0)), ((RECEPT_MAGNETS['S'][0], cable_cy, RECEPT_PIN_Z), (0, mom, 0))]
        b_rec, b_rec_mag = field(rec_dip)
        b_both, b_both_mag = field(rec_dip + cab_dip)
        return {
            'receptacle': 'ATTEND 303C-C4115-30-04, MagneticReceptacle.step (vendor geometry, rigid placement)',
            'face_flush_mm': {'receptacle_face_y': round(rec_face.BoundBox.YMin, 4), 'skin_dock_face_y': round(skin_face.BoundBox.YMin, 4),
                              'receptacle_minus_skin_mm': round(flush, 4), 'note': '+ = receptacle face recessed, - = proud'},
            'skin_vs_receptacle_overlap_mm3': round(common_volume(skin, rec), 4),
            'receptacle_to_cover_min_gap_mm': round(rec.distToShape(cov)[0], 4),
            'land_under_flange': {'bearing_area_mm2': round(bearing, 2), 'flange_underside_area_mm2': round(flange_area, 2),
                                  'land_height_mm': LAND_H, 'land_margin_mm': LAND_MARGIN},
            'cover_walls_mm': walls,
            'carrier': {'bottom_above_fcu_mm': round(BOARD_F_Y - car.BoundBox.YMax, 3), 'spring_working_height_mm': SPRING_WORK_H,
                        'spring_free_mm': SPRING_FREE_H, 'spring_working_range_mm': list(SPRING_WORK_RANGE),
                        'receptacle_overlap_mm3': round(common_volume(car, rec), 4), 'nearest_non_spring_fcu_part': nearest(car)},
            'springs': springs,
            'tails_and_magnets': {'tail_tips_above_fcu_mm': round(BOARD_F_Y - RECEPT_TAIL_END_Y, 3),
                                  'receptacle_back_above_fcu_mm': round(BOARD_F_Y - recb.YMax, 3),
                                  'tail_tips_past_carrier_bottom_mm': round(RECEPT_TAIL_END_Y - CARRIER_BOTTOM_Y, 3),
                                  'magnet_ends_above_fcu_mm': round(BOARD_F_Y - RECEPT_TAIL_END_Y, 3),
                                  'nearest_fcu_part_to_receptacle': nearest(rec), 'nearest_fcu_part_to_magnets': nearest(magnets)},
            'mated_cable_head': {'overlap_mm3': head_hits, 'from_cable_fit': cable_fit.get('mated')},
            'magnetometer_U81': {
                'point_xyz_mm': list(u81),
                'model': 'two point dipoles, N48 Br %.2f T, dia %.1f x %.1f mm (m = %.4f A m2), centres at Y %.2f; N at X %.3f moment -Y, S at X %.3f moment +Y'
                         % (BR, RECEPT_MAGNET_D, mag_len, mom, cy, RECEPT_MAGNETS['N'][0], RECEPT_MAGNETS['S'][0]),
                'receptacle_only_uT_xyz': b_rec, 'receptacle_only_uT': b_rec_mag,
                'cable_mated_uT_xyz': b_both, 'cable_mated_uT': b_both_mag,
                'drift_20K_at_-0.12pct_per_K_uT': round(b_rec_mag * 0.0012 * 20, 2),
                'drift_20K_cable_mated_uT': round(b_both_mag * 0.0012 * 20, 2),
                'earth_field_for_scale_uT': '25..65',
                'scope': 'Far-field estimate (the magnets are 25..39 mm away, about 10x their size); steel parts on the board are not in it; the cable magnets add only while it is mated.'},
        }

    def common_volume(a, b):
        """Common volume with a bounding-box prefilter over b's solids."""
        total = 0.0
        ab = a.BoundBox
        for s in (b.Solids or [b]):
            if not ab.intersect(s.BoundBox):
                continue
            try:
                total += a.common(s).Volume
            except Exception as e:
                log(name, 'common failed', str(e))
        return total

    rigid = ['MetalBody', 'ThinRearNut', 'FlangeTray', 'RearCover', 'MotorThermistorCap', 'ButtonSW1', 'ButtonSW2', 'InternalCradle', 'CradleWireGuide',
             'MagneticReceptacle', 'ContactCarrier']
    hits = []
    pairs = list(itertools.combinations(rigid, 2)) + [(r, 'PCB') for r in rigid]
    for a, b in pairs:
        v = common_volume(shapes[a], shapes[b])
        log(name, 'overlap', a, b, round(v, 4))
        if v > 1e-3:
            hits.append({'a': a, 'b': b, 'mm3': round(v, 3)})

    # Connector withdrawal: the mating plug slides +Z out of each B.Cu housing.
    withdraw = []
    for ref, ((x, z), w, d, h) in CONNECTORS.items():
        box = box_xyz(x - w / 2, x + w / 2, BOARD_B_Y, BOARD_B_Y + h, z + d / 2, z + d / 2 + CONNECTOR_WITHDRAW)
        v_tray = common_volume(shapes['FlangeTray'], box)
        v_nut = common_volume(shapes['ThinRearNut'], box)
        inside = box.BoundBox.ZMax <= FLANGE_Z / 2 - WALL
        withdraw.append({'ref': ref, 'z_top_mm': round(box.BoundBox.ZMax, 2), 'tray_overlap_mm3': round(v_tray, 3), 'nut_overlap_mm3': round(v_nut, 3), 'inside_cavity': inside})

    # Buttons pressed: each plunger moved in by its full travel must still clear the cover and touch
    # only its switch (the nose on the static actuator model; anything else is a collision).
    pressed = []
    for label in ('ButtonSW1', 'ButtonSW2'):
        inst = shapes[label].copy(); inst.translate(App.Vector(0, BUTTON_TRAVEL, 0))
        touched = []
        for sol in pcb.Solids:
            if inst.BoundBox.intersect(sol.BoundBox) and inst.common(sol).Volume > 1e-4:
                sb = sol.BoundBox; touched.append([round(v, 2) for v in (sb.XMin, sb.ZMin, sb.XMax, sb.ZMax)])
        pressed.append({'button': label, 'travel_mm': round(BUTTON_TRAVEL, 2), 'cover_overlap_mm3': round(common_volume(inst, shapes['RearCover']), 4),
                        'board_solids_touched_xz': touched, 'ok': len(touched) == 1})
        log(name, 'pressed', label, pressed[-1])

    magnetic = magnetic_checks()

    # Clearances worth reading off
    clear = {
        'nut_face_to_tallest_B_part_mm': round(NUT_Y[0] - (BOARD_B_Y + B_PART_H), 2),
        'stub_tip_to_board_B_face_mm': round(STUB_TIP_Y - BOARD_B_Y, 2),
        'antenna_end_to_nut_corner_mm': round(abs(ANTENNA_END_X) - 13.86, 2),
        'flange_depth_mm': round(SHOULDER_Y - COVER_OUT_Y, 2),
        'button_pretravel_mm': BUTTON_PRETRAVEL,
        'button_total_travel_mm': round(BUTTON_TRAVEL, 2),
        'button_head_proud_of_cover_mm': BUTTON_PROUD,
        'silicone_over_button_head_mm': round(BUTTON_HEAD_TOP_Y - (COVER_OUT_Y - SKIN_T_FACE), 2),
        'button_flange_to_switch_body_pressed_mm': round((BOARD_F_Y - SWITCH_BODY_H) - (COVER_IN_Y + BUTTON_TRAVEL), 2),
        'button_boss_underside_above_fcu_mm': round(BOARD_F_Y - (COVER_IN_Y + BUTTON_BOSS_H), 2),
        'button_radial_clearance_mm': round((BUTTON_BORE_D - BUTTON_HEAD_D) / 2, 2),
        'device_length_mm': round(shapes['MotorThermistorCap'].BoundBox.YMax - (COVER_OUT_Y - SKIN_T_FACE), 2),
    }
    internals_fit = json.load(open(MECH + '/internals-fit.json')) if os.path.exists(MECH + '/internals-fit.json') else None
    seal_fit = json.load(open(MECH + '/cap-seal-fit.json'))
    seal_fit['assembly_checks'] = []
    for other in ('MetalBody', 'MotorThermistorCap', 'Internals'):
        overlap = common_volume(shapes['CapFaceSeal'], shapes[other])
        gap = shapes['CapFaceSeal'].distToShape(shapes[other])[0]
        seal_fit['assembly_checks'].append({'other': other, 'overlap_mm3': round(overlap, 6), 'gap_mm': round(gap, 6)})
        assert overlap < 1e-3, 'nose seal intersects ' + other
        if other != 'Internals':
            assert gap < 1e-4, 'nose seal misses ' + other
    log(name, 'nose_seal', json.dumps(seal_fit))
    ImportGui.export(roots, MECH + '/' + name + '.step')
    # Same assembly with the skin and cover left off, to see the board seated in the tray.
    open_roots = [r for r in roots if r.Label not in ('FlangeSkin', 'RearCover')]
    ImportGui.export(open_roots, MECH + '/' + name + '-open.step')
    # Cutaway: the enclosure parts halved at Z = 0 (the +Z half removed), the board and internals whole.
    halfspace = box_xyz(-200, 200, -200, 200, 0, 200)
    cut_objs = []
    for label, path, color, place in PARTS:
        if label in ('PCB', 'Internals', 'InternalCradle', 'CradleWireGuide', 'MagneticReceptacle', 'ContactCarrier'):
            continue
        half = shapes[label].cut(halfspace)
        o = doc.addObject('Part::Feature', label + '_cut')
        o.Label = label + ' (cutaway)'; o.Shape = half
        doc.recompute()
        if o.ViewObject is not None:
            o.ViewObject.ShapeColor = color
        cut_objs.append(o)
    whole = [r for r in roots if r.Label in ('PCB', 'Internals', 'InternalCradle', 'CradleWireGuide', 'MagneticReceptacle', 'ContactCarrier')]
    ImportGui.export(cut_objs + whole, MECH + '/' + name + '-cutaway.step')
    for o in cut_objs:
        o.ViewObject.Visibility = False
    module_roots = [r for r in roots if r.Label in ('Internals','InternalCradle','CradleWireGuide')]
    ImportGui.export(module_roots, MECH + '/compass-internal-module.step')
    # Exploded inspection view: guide lifted +Z to expose battery loading and band slots.
    exploded=[]
    for label in ('InternalCradle','CradleWireGuide','Internals'):
        o=doc.addObject('Part::Feature',label+'_exploded');o.Shape=shapes[label].copy()
        if label=='CradleWireGuide':o.Placement.Base=App.Vector(0,0,20)
        o.ViewObject.ShapeColor=(0.90,0.45,0.12) if label=='InternalCradle' else (0.95,0.69,0.22) if label=='CradleWireGuide' else (0.62,0.66,0.72)
        exploded.append(o)
    doc.recompute();ImportGui.export(exploded, BUILD + '/cradle-exploded.step')
    for o in exploded:o.ViewObject.Visibility=False
    # Focused section of the existing joint: metal cut at Z=0, installed seal
    # shown whole so the ring is easy to inspect in the viewer.
    joint_objs = []
    joint_box = box_xyz(-40, 40, 61, 67, -40, 0)
    for label in ('MetalBody', 'MotorThermistorCap', 'CapFaceSeal'):
        section = shapes[label] if label == 'CapFaceSeal' else shapes[label].common(joint_box)
        assert section.isValid()
        o = doc.addObject('Part::Feature', label + '_joint_section')
        o.Label = label + ' (joint section)'; o.Shape = section
        o.ViewObject.ShapeColor = (0.065, 0.070, 0.080) if label == 'CapFaceSeal' else (0.76, 0.77, 0.79)
        joint_objs.append(o)
    doc.recompute()
    ImportGui.export(joint_objs, BUILD + '/cap-seal-joint-section.step')
    for o in joint_objs:
        o.ViewObject.Visibility = False
    doc.saveAs(MECH + '/' + name + '.FCStd')
    for f in os.listdir(MECH):
        if f.endswith('.FCBak'):
            os.replace(MECH + '/' + f, BUILD + '/' + f)
    report = {
        'pcb_step': 'compass-one-board.step', 'pcb_placement': 'X = kx - 100, Z = 100 - ky, F.Cu face at Y %.2f' % BOARD_F_Y,
        'flange_outline_mm': [FLANGE_X, FLANGE_Z], 'board_mm': [BOARD_X, BOARD_Z, BOARD_T],
        'hard_part_overlaps': hits, 'magnetic_interface': magnetic, 'connector_withdrawal': withdraw, 'buttons_pressed': pressed, 'clearances': clear,
        'internals': internals_fit,
        'temporary_filtered_board_solids': [[round(v, 2) for v in (b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax)] for b in OLD_TARGETS],
        'nose_seal': seal_fit,
        'cradle': json.load(open(MECH + '/cradle-fit.json')),
        'scope': 'Nominal rigid geometry only. Wire dressing, tolerances, nut torque access, screw engagement, skin tooling and the dock mate are not checked here.',
    }
    with open(MECH + '/device-fit.json', 'w') as f:
        f.write(json.dumps(report, indent=2) + '\n')
    log(name, json.dumps(report))
    log(name, 'OK')
except Exception:
    import traceback
    log(name, 'ERROR', traceback.format_exc())
    exit_code = 1
finally:
    os._exit(exit_code)
