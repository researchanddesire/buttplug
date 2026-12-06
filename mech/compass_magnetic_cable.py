"""Build and check the standalone Compass magnetic cable head in FreeCAD.

Set COMPASS_CABLE_MECH to this directory. Run with COMPASS_CABLE_PREPARE=1 in
freecadcmd first, then run the script in the FreeCAD GUI offscreen.
"""

from hashlib import sha256
import json
import math
import os
from pathlib import Path
import traceback

import FreeCAD as App
import Part


MECH = Path(os.environ["COMPASS_CABLE_MECH"])
BUILD = MECH.parent / "build" / "mech" / "compass-magnetic-cable"
DEVICE = MECH / "compass-device.FCStd"
# SECTION and DOCK were removed in the Dec 6 cleanup (they are in Git history), so this
# script no longer reruns as-is. CompassMagneticCable.FCStd/.step are the saved results.
SECTION = MECH / "CompactFlushContactSection.FCStd"
SECTION_FIT = MECH / "compact-flush-contact-fit.json"
DOCK = MECH / "CompactMagneticDock.FCStd"
DOCK_FIT = MECH / "compact-magnetic-dock-fit.json"
NAME = "CompassMagneticCable"
V = App.Vector
EPS = 1e-5

# Device datums in mm. The cable approaches along +Y onto the -Y face.
FACE_Y = -25.9
PIN_Z = -7.5
PIN_X = (2.0, 8.0, 14.0, 20.0)
PAD_RADIUS = 1.5875
PIN_RADIUS = 0.55
PIN_TRAVEL = 0.40
FACE_STANDOFF = 0.50
HEAD_FACE = FACE_Y - FACE_STANDOFF
HEAD_BACK = HEAD_FACE - 7.50
HEAD_WIDTH = 65.0
HEAD_BOTTOM_Z = -22.20
HEAD_TOP_Z = -3.80
GUIDE_END_Y = -22.40
GUIDE_INNER_X = 29.94
GUIDE_BOTTOM_Z = -20.25
GUIDE_LEAD_LENGTH = 1.05
GUIDE_LEAD_OPENING = 0.45
THUMB_MAX_X = 39.5
PEEL_PREVIEW_DEG = 25
CABLE_DIAMETER = 3.5
CABLE_LENGTH_MM = 1000
VISIBLE_CABLE_LENGTH = 35.0
BUTTON_ACCESS_DIAMETER = 10.0
KEEPER_SITES = ((-8.0, -9.0), (22.0, -3.0))
KEEPER_FACE_Y = -23.60
KEEPER_THICKNESS = 0.50
KEEPER_RADIUS = 1.70
KEEPER_POCKET_RADIUS = 1.80
COVER_FRONT_Y, COVER_REAR_Y = -24.60, -23.00
NETS = ("GND", "USB D−", "USB D+", "5 V")
COLORS = {
    "polymer": (0.18, 0.36, 0.57),
    "rubber": (0.10, 0.19, 0.30),
    "spring": (0.82, 0.59, 0.22),
    "metal": (0.71, 0.73, 0.77),
    "skin": (0.45, 0.30, 0.58),
    "magnet": (0.56, 0.59, 0.65),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cylinder(radius, y0, y1, x, z):
    return Part.makeCylinder(radius, y1 - y0, V(x, y0, z), V(0, 1, 0))


def rounded_face(x0, x1, z0, z1, radius):
    shape = box(x0, x1, HEAD_BACK, HEAD_FACE, z0, z1)
    vertical = [edge for edge in shape.Edges if edge.BoundBox.YLength > HEAD_FACE - HEAD_BACK - 0.001]
    return shape.makeFillet(radius, vertical)


def prepare():
    fit = json.loads(SECTION_FIT.read_text())
    assert digest(SECTION) == fit["native_sha256"]
    assert fit["target_face_diameter_mm"] == 2 * PAD_RADIUS
    assert [r["axis_xz_mm"] for r in fit["contacts"]] == [[x, PIN_Z] for x in PIN_X]
    assert all(r["outer_face_y_mm"] == FACE_Y for r in fit["contacts"])
    dock = json.loads(DOCK_FIT.read_text())
    assert [r[0] for r in dock["contact_centers_mm"]] == list(PIN_X)
    dock_native = App.openDocument(str(DOCK))
    dock_base = dock_native.Base.Shape.copy()
    dock_base.translate(V(0, FACE_Y, PIN_Z - dock["contact_centers_mm"][0][2]))
    dock_base.exportBrep(str(BUILD / "DockBase.brep"))
    App.closeDocument(dock_native.Name)

    section = App.openDocument(str(SECTION))
    for name in ("Skin", "Cover", *(f"Target{i}" for i in range(1, 5))):
        item = section.getObject(name)
        assert item.Shape.isValid() and item.Shape.Solids
        item.Shape.exportBrep(str(BUILD / f"{name}.brep"))
    App.closeDocument(section.Name)
    device = App.openDocument(str(DEVICE))
    for name in ("MetalBody", "MotorThermistorCap"):
        item = device.getObjectsByLabel(name)[0]
        assert item.Shape.isValid() and item.Shape.Solids
        item.Shape.exportBrep(str(BUILD / f"{name}.brep"))
    App.closeDocument(device.Name)
    (BUILD / "sources.json").write_text(json.dumps({
        "device_sha256": digest(DEVICE), "section_sha256": digest(SECTION),
        "section_fit_sha256": digest(SECTION_FIT), "dock_sha256": digest(DOCK),
        "dock_fit_sha256": digest(DOCK_FIT),
    }, indent=2) + "\n")


def guide_lip(flat, entry):
    profiles = []
    for y, (x0, x1, z0, z1) in (
            (HEAD_FACE - 0.15, flat), (GUIDE_END_Y - GUIDE_LEAD_LENGTH, flat),
            (GUIDE_END_Y, entry)):
        points = [V(x0, y, z0), V(x1, y, z0), V(x1, y, z1), V(x0, y, z1)]
        profiles.append(Part.makePolygon(points + points[:1]))
    return Part.makeLoft(profiles, True, True).removeSplitter()


def cable_parts():
    half_w = HEAD_WIDTH / 2
    head = rounded_face(-half_w, half_w, HEAD_BOTTOM_Z, HEAD_TOP_Z, 3.0)
    thumb = rounded_face(23.0, THUMB_MAX_X, -20.8, -10.6, 3.1)
    magnet_lobe = rounded_face(16.3, 27.7, -8.5, -0.75, 2.6)
    head = head.fuse([thumb, magnet_lobe])
    # Form the bottom edge and two side guide lips in the cable overmold.
    # Their smooth inner faces follow the clearances to the saved flange.
    left = guide_lip((-half_w, -GUIDE_INNER_X, -12.3, -8.0),
                     (-half_w, -GUIDE_INNER_X - GUIDE_LEAD_OPENING, -12.3, -8.0))
    right = guide_lip((GUIDE_INNER_X, half_w, -12.3, -8.0),
                      (GUIDE_INNER_X + GUIDE_LEAD_OPENING, half_w, -12.3, -8.0))
    toe = guide_lip((-10.5, 12.5, HEAD_BOTTOM_Z, GUIDE_BOTTOM_Z),
                    (-10.5, 12.5, HEAD_BOTTOM_Z, GUIDE_BOTTOM_Z - GUIDE_LEAD_OPENING))
    guide = left.fuse([right, toe])
    head = head.fuse(guide)
    # Leave thumb space around the plug's two button domes.
    relief = box(-25, -3.2, HEAD_BACK - 0.1, HEAD_FACE + 0.1, -5.65, -3.6)
    head = head.cut(relief).removeSplitter()
    # The metal tips move through bores. An insulating face surrounds them.
    head = head.cut([cylinder(1.1, HEAD_FACE - 1.5, HEAD_FACE + 0.05, x, PIN_Z) for x in PIN_X])
    # The left keeper moves away from the existing PCB screw pilot. This
    # location is also a candidate for the dock's matching magnet.
    magnets = [cylinder(1.55, HEAD_FACE - 1.9, HEAD_FACE - 0.4, x, z)
               for x, z in KEEPER_SITES]
    assert all(abs(magnet.Volume - magnet.common(head).Volume) < EPS for magnet in magnets)
    head = head.cut(magnets).removeSplitter()
    stops = Part.makeCompound([cylinder(1.05, HEAD_FACE, FACE_Y, x, z)
                               for x, z in ((-18, -9), (23.4, -7.5), (1, -13))])
    pins = [cylinder(PIN_RADIUS, HEAD_FACE - 0.7, FACE_Y, x, PIN_Z) for x in PIN_X]
    free_pins = [cylinder(PIN_RADIUS, HEAD_FACE - 0.7, FACE_Y + PIN_TRAVEL, x, PIN_Z) for x in PIN_X]
    boot_axis = V(-1, 0, 0)
    exit_y, exit_z = HEAD_BACK + 3.95, -15.0
    boot = Part.makeCone(3.15, CABLE_DIAMETER / 2, 12.0, V(-half_w + 0.25, exit_y, exit_z), boot_axis)
    cable = Part.makeCylinder(CABLE_DIAMETER / 2, VISIBLE_CABLE_LENGTH,
                              V(-half_w - 11.75, exit_y, exit_z), boot_axis)
    assert head.isValid() and len(head.Solids) == 1
    return head, guide, stops, pins, free_pins, magnets, boot, cable


def translated(shape, x=0.0, y=0.0, z=0.0):
    copy = shape.copy()
    copy.translate(V(x, y, z))
    return copy


def twist(shape, angle, x=0.0, y=0.0, z=0.0):
    copy = shape.copy()
    copy.rotate(V(11, FACE_Y, PIN_Z), V(0, 1, 0), angle)
    copy.translate(V(x, y, z))
    return copy


def peel_placement(angle):
    return App.Placement(V(), App.Rotation(V(0, 0, 1), -angle),
                         V(-GUIDE_INNER_X, GUIDE_END_Y, -11))


def placed(shape, placement):
    copy = shape.copy()
    copy.Placement = placement.multiply(copy.Placement)
    return copy


def overlap(a, b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.0
    return a.common(b).Volume


def keeper_parts(cover, skin, targets, magnets):
    pockets = []
    keepers = []
    for x, z in KEEPER_SITES:
        roof = cylinder(KEEPER_POCKET_RADIUS, COVER_FRONT_Y, KEEPER_FACE_Y, x, z)
        assert abs(overlap(roof, cover) - roof.Volume) < EPS, "Insufficient cover roof above keeper"
        pockets.append(cylinder(KEEPER_POCKET_RADIUS, KEEPER_FACE_Y, COVER_REAR_Y + 0.1, x, z))
        keepers.append(cylinder(KEEPER_RADIUS, KEEPER_FACE_Y, KEEPER_FACE_Y + KEEPER_THICKNESS, x, z))
    pocketed_cover = cover.cut(pockets).removeSplitter()
    assert pocketed_cover.isValid() and len(pocketed_cover.Solids) == 1
    assert all(overlap(keeper, solid) <= EPS for keeper in keepers for solid in (pocketed_cover, skin, *targets))
    gaps = [round(keeper.distToShape(magnet)[0], 6) for keeper, magnet in zip(keepers, magnets)]
    return pocketed_cover, keepers, gaps


def checked_poses(skin, targets, head, guide, stops, pins, free_pins, boot):
    pin_gap = [round(target.distToShape(pin)[0], 6) for target, pin in zip(targets, pins)]
    assert pin_gap == [0.0] * len(PIN_X)
    aligned = [{"retreat_mm": retreat, "housing_overlap_mm3":
                round(overlap(translated(head, y=-retreat), skin), 6)}
               for retreat in (10, 6, 3, 1, PIN_TRAVEL, 0)]
    assert all(p["housing_overlap_mm3"] <= EPS for p in aligned), aligned
    for stop in stops.Solids:
        assert overlap(stop, skin) <= EPS
        assert stop.distToShape(skin)[0] < EPS

    # At this plane free pins could first touch metal. test any geometric
    # pin/accessory alignment on a defined offset grid against the guide lips.
    reversed_poses = []
    for angle in (0, 90, 180, 270):
        rotation = App.Rotation(V(0, 1, 0), angle)
        rotated = [rotation.multVec(V(x - 11, 0, 0)) for x in PIN_X]
        for dx in (-18, -15, -12, -9, -6, -4, -3, 0, 3, 4, 6, 9, 12, 15, 18):
            for dz in (-9, -6, -3, -2, 0, 2, 3, 6, 9):
                wrong_pairs = []
                for index, point in enumerate(rotated):
                    px, pz = point.x + 11 + dx, point.z + PIN_Z + dz
                    for target_index, target_x in enumerate(PIN_X):
                        if index == target_index:
                            continue
                        if math.hypot(px - target_x, pz - PIN_Z) <= PAD_RADIUS + PIN_RADIUS:
                            wrong_pairs.append([NETS[index], NETS[target_index]])
                if wrong_pairs:
                    wrong_guide = twist(guide, angle, dx, -PIN_TRAVEL, dz)
                    volume = overlap(wrong_guide, skin)
                    reversed_poses.append({"angle_deg": angle, "offset_xz_mm": [dx, dz],
                                           "guide_overlap_at_first_metal_plane_mm3": round(volume, 6),
                                           "candidate_wrong_pairs": wrong_pairs})

    # Lift the tab on the right. Rolling about the left guide lets the free
    # VBUS pin leave first during this modeled peel direction.
    peel = []
    housing = Part.makeCompound([head, stops, boot])
    for degrees in (0, 0.25, 0.5, 0.6, 0.75, 1, 3, 5, 10, 15, 20, 25, 30):
        pose = peel_placement(degrees)
        peeled = placed(housing, pose)
        gaps = [round(placed(pin, pose).distToShape(target)[0], 6) for pin, target in zip(free_pins, targets)]
        peel.append({"angle_deg": degrees, "housing_overlap_mm3": round(overlap(peeled, skin), 6),
                     "free_pin_to_own_pad_gap_mm": dict(zip(NETS, gaps))})
    assert all(p["housing_overlap_mm3"] <= EPS for p in peel), peel
    assert any(p["free_pin_to_own_pad_gap_mm"]["5 V"] > EPS and
               p["free_pin_to_own_pad_gap_mm"]["GND"] <= EPS for p in peel)
    return pin_gap, aligned, reversed_poses, peel


def add(doc, group, name, label, shape, finish):
    assert shape.isValid() and shape.Solids, label
    obj = doc.addObject("Part::Feature", name)
    obj.Label = label
    obj.Shape = shape
    obj.ViewObject.ShapeColor = COLORS[finish]
    group.addObject(obj)
    return obj


def write_report(sources, head, pin_gap, aligned, reversed_poses, peel, keeper_gaps, dock_overlap, path):
    unblocked = [row for row in reversed_poses if row["guide_overlap_at_first_metal_plane_mm3"] <= EPS]
    bounds = head.optimalBoundingBox(False, False)
    report = {
        "sources": sources,
        "head_size_xyz_mm_excluding_cable": [round(v, 3) for v in (bounds.XLength, bounds.YLength, bounds.ZLength)],
        "contact_pitch_mm": 6.0, "pad_diameter_mm": 2 * PAD_RADIUS,
        "nominal_pogo_compression_mm": PIN_TRAVEL, "seated_pin_gap_mm": pin_gap,
        "proposed_cable_length_mm": CABLE_LENGTH_MM, "modeled_cable_stub_mm": VISIBLE_CABLE_LENGTH,
        "button_access_gauge_diameter_mm": BUTTON_ACCESS_DIAMETER,
        "seated_cable_head_interference_with_compact_dock_mm3": round(dock_overlap, 5),
        "keeper_proposal": {
            "center_xz_mm": KEEPER_SITES,
            "previous_left_keeper_center_xz_mm": [-3.0, -7.5],
            "passive_disk_diameter_mm": 2 * KEEPER_RADIUS, "disk_thickness_mm": KEEPER_THICKNESS,
            "checked_cover_web_mm": round(KEEPER_FACE_Y - COVER_FRONT_Y, 6),
            "magnet_to_keeper_nominal_gap_mm": keeper_gaps,
        },
        "aligned_approach": aligned,
        "wrong_pin_alignment_sample_count": len(reversed_poses),
        "wrong_pin_alignment_cases_without_guide_interference": unblocked,
        "wrong_pin_alignment_cases": reversed_poses,
        "peel_poses": peel,
        "scope": "Rigid housing and nominal axial approaches on the sampled grid. "
                 "Magnetic capture, compliance, electrical sequencing, USB and wet use require bench checks. "
                 "The wire is a short visual stub. PCB, protection, USB-C end and production cable stack are outside this CAD."
    }
    path.write_text(json.dumps(report, indent=2) + "\n")


def model():
    sources = json.loads((BUILD / "sources.json").read_text())
    for key, path in (("device_sha256", DEVICE), ("section_sha256", SECTION),
                      ("section_fit_sha256", SECTION_FIT), ("dock_sha256", DOCK),
                      ("dock_fit_sha256", DOCK_FIT)):
        assert sources[key] == digest(path), f"Refresh {path.name}"
    skin = Part.read(str(BUILD / "Skin.brep"))
    cover = Part.read(str(BUILD / "Cover.brep"))
    dock_base = Part.read(str(BUILD / "DockBase.brep"))
    targets = [Part.read(str(BUILD / f"Target{i}.brep")) for i in range(1, 5)]
    head, guide, stops, pins, free_pins, magnets, boot, cable = cable_parts()
    pocketed_cover, keepers, keeper_gaps = keeper_parts(cover, skin, targets, magnets)
    for button_x in (-17, -9):
        gauge = cylinder(BUTTON_ACCESS_DIAMETER / 2, HEAD_BACK - 15, FACE_Y, button_x, 0)
        assert overlap(gauge, head) <= EPS, "Cable head obstructs a plug control"
    checks = checked_poses(skin, targets, head, guide, stops, pins, free_pins, boot)
    dock_overlap = overlap(head, dock_base)
    assert dock_overlap > 100, "Cable head must block simultaneous docking"
    write_report(sources, head, *checks, keeper_gaps, dock_overlap, BUILD / "fit.json")
    print("wrong pin approaches without an early mechanical block:", sum(
        r["guide_overlap_at_first_metal_plane_mm3"] <= EPS for r in checks[2]), flush=True)
    if not App.GuiUp:
        return

    import ImportGui

    doc = App.newDocument(NAME)
    plug = doc.addObject("App::Part", "FlushPlug")
    plug.Label = "Compact Compass with flush targets"
    cord = doc.addObject("App::Part", "CableHead")
    cord.Label = "Guided magnetic head and peel tab"
    plug_objects = [add(doc, plug, "FlangeSkin", "Silicone flange", skin, "skin")]
    for name in ("MetalBody", "MotorThermistorCap"):
        plug_objects.append(add(doc, plug, name, name, Part.read(str(BUILD / f"{name}.brep")), "metal"))
    for index, (target, net) in enumerate(zip(targets, NETS), 1):
        plug_objects.append(add(doc, plug, f"Target{index}", f"CT{index} {net}", target, "spring"))
    add(doc, plug, "PocketedCover", "Cover trial with two blind keeper pockets",
        pocketed_cover, "rubber").Visibility = False
    for index, keeper in enumerate(keepers, 1):
        add(doc, plug, f"Keeper{index}", f"Passive keeper {index} envelope", keeper, "magnet").Visibility = False
    cord_objects = [add(doc, cord, "Housing", "Cable head with two side guides and bottom toe", head, "polymer"),
                    add(doc, cord, "Stops", "Soft seating stops", stops, "rubber"),
                    add(doc, cord, "Boot", "Tapered strain-relief boot envelope", boot, "rubber"),
                    add(doc, cord, "Cable", "A short portion of the 1 m cable", cable, "rubber")]
    for index, (pin, free_pin) in enumerate(zip(pins, free_pins), 1):
        obj = add(doc, cord, f"Pin{index}", f"{NETS[index-1]} spring contact", pin, "spring")
        obj.addProperty("App::PropertyLength", "NominalCompression")
        obj.NominalCompression = round(free_pin.BoundBox.YMax - pin.BoundBox.YMax, 3)
        cord_objects.append(obj)
    for index, magnet in enumerate(magnets, 1):
        add(doc, cord, f"Magnet{index}", f"Buried magnet {index} envelope", magnet, "magnet").Visibility = False
    doc.recompute()
    native = MECH / f"{NAME}.FCStd"
    if native.exists():
        (BUILD / native.name).write_bytes(native.read_bytes())
    doc.saveAs(str(native))
    stage = BUILD / f"{NAME}.step"
    ImportGui.export(plug_objects + cord_objects, str(stage))
    exchange = Part.read(str(stage))
    source = [solid for obj in plug_objects + cord_objects for solid in obj.Shape.Solids]
    assert exchange.isValid() and len(exchange.Solids) == len(source)
    assert abs(sum(s.Volume for s in exchange.Solids) - sum(s.Volume for s in source)) < 0.15
    destination = MECH / stage.name
    os.replace(stage, destination)
    cord.Placement = peel_placement(PEEL_PREVIEW_DEG)
    doc.recompute()
    peel_stage = BUILD / f"{NAME}Peel.step"
    ImportGui.export(plug_objects + [cord], str(peel_stage))
    peel_exchange = Part.read(str(peel_stage))
    assert peel_exchange.isValid() and len(peel_exchange.Solids) >= len(source)
    peel_path = MECH / peel_stage.name
    os.replace(peel_stage, peel_path)
    report = json.loads((BUILD / "fit.json").read_text())
    report.update({"native_sha256": digest(native), "step_sha256": digest(destination),
                   "peel_step_sha256": digest(peel_path), "peel_preview_deg": PEEL_PREVIEW_DEG})
    (MECH / "compass-magnetic-cable-fit.json").write_text(json.dumps(report, indent=2) + "\n")
    for backup in MECH.glob(f"{NAME}.*.FCBak"):
        backup.replace(BUILD / backup.name)


BUILD.mkdir(parents=True, exist_ok=True)
try:
    if os.environ.get("COMPASS_CABLE_PREPARE") == "1":
        prepare()
    else:
        model()
    (BUILD / "run.log").write_text("Completed cable head check.\n")
except Exception:
    (BUILD / "run.log").write_text(traceback.format_exc())
    os._exit(1)
os._exit(0)
