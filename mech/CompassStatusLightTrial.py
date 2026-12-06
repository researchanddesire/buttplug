"""Compass status-light placement trial in the device frame, with Z up and -Y outward.

Use FreeCADCmd with COMPASS_LIGHT_MODE=prepare, then the offscreen GUI with
COMPASS_LIGHT_MODE=build. COMPASS_LIGHT_WORK points at a scratch folder
containing drawing.pdf (Bivar rev F), populated-board.step, board.sha256,
board-export.log and positions.csv. Generate the board inputs with Backplane's
KiCad CLI using pcb export step --subst-models --no-dnp and pcb export pos
--format csv --units mm --side both --exclude-dnp. Record the PCB SHA-256 before
export and verify it again afterward. Run a fresh FreeCAD process with
COMPASS_LIGHT_MODE=verify to reopen the native file and verify its STEP.
"""
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import traceback

import FreeCAD as App
import Part


NAME = "CompassStatusLightTrial"
MECH = Path(os.environ["COMPASS_LIGHT_MECH"]).resolve()
WORK = Path(os.environ["COMPASS_LIGHT_WORK"]).resolve()
BOARD = MECH.parent / "boards" / "compass-one-board" / "compass-one-board.kicad_pcb"
NATIVE = MECH / f"{NAME}.FCStd"
STEP = MECH / f"{NAME}.step"
FIT = MECH / f"{NAME}.fit.json"
CHILD_STUDY = Path("/tmp/compass-led-study-1795797956125")

# Package and position, in millimetres.
PCB_CENTER = (114.90, 92.20)
CENTER_X, CENTER_Z = 14.90, 7.80
LED_X, LED_Z, LED_HEIGHT = 2.20, 2.00, 0.84
MOUNT_HEIGHT = 0.085
LAND_RESERVE_XZ = 2.60
SKIN_THICKNESS = 1.30
COVER_THICKNESS = 1.60
VIEW_RAY_START_Y = -60.0
MARK_WITNESS_D = 2.50

# Bivar PLPC2-XXX rev F, page 1. The inch dimensions control this trial
# because the drawing's one-decimal metric equivalents are rounded.
DRAWING_URL = "https://www.bivar.com/parts_content/Datasheets/PLPC2-XXX.pdf"
FAMILY_URL = "https://www.bivar.com/light-pipes/rigid-panel-press-fit/plpc/"
INCH = 25.4
PIPE_LENGTH = 0.100 * INCH
SHAFT_D = 0.074 * INCH
LENS_D = 0.089 * INCH
RIB_D = 0.084 * INCH  # Reference across opposite rib tips.
CONE_ANGLE = 60.0
HOLE_D = 0.078 * INCH
HOLE_PLUS, HOLE_MINUS = 0.001 * INCH, 0.002 * INCH
DRAWING_CSINK_DEPTH = 0.008 * INCH
DRAWING_THREE_DECIMAL_TOL = 0.005 * INCH
# Rib length, width and entry ramp are undimensioned in the customer drawing.
# Represent their press-fit envelope without assigning manufacturing limits.
RIB_WIDTH, RIB_LENGTH, RIB_RAMP = 0.11, 1.02, 0.18
RIB_EMBED = 0.05

BOOLEAN_EPS = 1e-6
V = App.Vector
AXIS = V(0, 1, 0)
sys.dont_write_bytecode = True
sys.path.insert(0, str(MECH))
from compass_datums import BOARD_F_Y, COVER_OUT_Y, pcb_matrix

COVER_IN_Y = COVER_OUT_Y + COVER_THICKNESS
SKIN_OUT_Y = COVER_OUT_Y - SKIN_THICKNESS
LED_BOTTOM = BOARD_F_Y - MOUNT_HEIGHT
LED_TOP = LED_BOTTOM - LED_HEIGHT
HALF_SLOPE = math.tan(math.radians(CONE_ANGLE / 2))
LENS_TAPER = (LENS_D - SHAFT_D) / (2 * HALF_SLOPE)
FLUSH_CSINK_DEPTH = (LENS_D - HOLE_D) / (2 * HALF_SLOPE)
MECH_SOURCES = {
    "flush": "CompactFlushContactSection.FCStd",
    "skin": "FlangeSkin.FCStd",
    "cable": "CompassMagneticCableKeyTrial.FCStd",
    "device": "compass-device.FCStd",
}
CABLE_PARTS = ("TrialShell", "UpperKey", "RearLid", "Stops", "Boot", "Cable")
COLORS = {
    "cover": (0.26, 0.30, 0.34), "skin": (0.63, 0.42, 0.70),
    "pipe": (0.24, 0.72, 0.85), "led": (0.97, 0.73, 0.22),
    "board": (0.14, 0.43, 0.29), "mount": (0.70, 0.60, 0.39),
    "cable": (0.76, 0.76, 0.71), "key": (0.41, 0.55, 0.63),
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def dims(value):
    return round(value, 6)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def centered_box(x_span, z_span, start_y, end_y):
    return box(CENTER_X - x_span / 2, CENTER_X + x_span / 2, start_y, end_y,
               CENTER_Z - z_span / 2, CENTER_Z + z_span / 2)


def cylinder(diameter, start_y, end_y):
    return Part.makeCylinder(diameter / 2, end_y - start_y,
                             V(CENTER_X, start_y, CENTER_Z), AXIS)


def cone(mouth_d, throat_d, start_y, depth):
    return Part.makeCone(mouth_d / 2, throat_d / 2, depth,
                         V(CENTER_X, start_y, CENTER_Z), AXIS)


def checked(shape, label):
    assert not shape.isNull() and shape.isValid() and shape.Solids, label
    return shape


def read_shape(document, name):
    obj = document.getObject(name)
    shape = obj.Shape.copy()
    parent = obj.getGlobalPlacement().multiply(obj.Placement.inverse())
    shape.Placement = parent.multiply(shape.Placement)
    return checked(shape, name)


def overlap(a, b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.0
    return abs(a.common(b).Volume)


def clearance(a, b):
    return a.distToShape(b)[0]


def axial_intervals(shape):
    line = Part.makeLine(V(CENTER_X, VIEW_RAY_START_Y, CENTER_Z),
                         V(CENTER_X, BOARD_F_Y + 1, CENTER_Z))
    return sorted([dims(e.BoundBox.YMin), dims(e.BoundBox.YMax)]
                  for e in shape.common(line).Edges if e.Length > BOOLEAN_EPS)


def hole_tool(depth):
    mouth_d = HOLE_D + 2 * HALF_SLOPE * depth
    through = cylinder(HOLE_D, COVER_OUT_Y - 0.1, COVER_IN_Y + 0.1)
    countersink = cone(mouth_d, HOLE_D, COVER_OUT_Y, depth)
    return checked(through.fuse(countersink).removeSplitter(), "bore tool")


def pipe_model():
    end_y = COVER_OUT_Y + PIPE_LENGTH
    shoulder_y = COVER_OUT_Y + LENS_TAPER
    lens = cone(LENS_D, SHAFT_D, COVER_OUT_Y, LENS_TAPER)
    shaft = cylinder(SHAFT_D, shoulder_y, end_y)
    core = checked(lens.fuse(shaft).removeSplitter(), "lens and shaft")

    # One trapezoidal rib, rotated around the body to make all four ribs.
    skirt_y = COVER_OUT_Y + (LENS_D - RIB_D) / (2 * HALF_SLOPE)
    rib_end_y = skirt_y + RIB_LENGTH
    inner = SHAFT_D / 2 - RIB_EMBED
    outer = RIB_D / 2
    points = [
        V(CENTER_X + inner, skirt_y, CENTER_Z - RIB_WIDTH / 2),
        V(CENTER_X + outer, skirt_y, CENTER_Z - RIB_WIDTH / 2),
        V(CENTER_X + outer, rib_end_y - RIB_RAMP, CENTER_Z - RIB_WIDTH / 2),
        V(CENTER_X + inner, rib_end_y, CENTER_Z - RIB_WIDTH / 2),
    ]
    rib = Part.Face(Part.makePolygon(points + points[:1])).extrude(V(0, 0, RIB_WIDTH))
    ribs = []
    for index in range(4):
        feature = rib.copy()
        feature.rotate(V(CENTER_X, COVER_OUT_Y, CENTER_Z), AXIS, 90 * index)
        ribs.append(feature)
    pipe = checked(core.fuse(ribs).removeSplitter(), "Bivar PLPC2-100")
    assert len(pipe.Solids) == 1
    return core, pipe


def board_geometry():
    export = WORK / "populated-board.step"
    raw = checked(Part.read(str(export)), export.name)
    raw.Placement = App.Placement(pcb_matrix()).multiply(raw.Placement)
    solids = raw.Solids
    board = max(solids, key=lambda s: s.BoundBox.XLength * s.BoundBox.ZLength)
    assert abs(board.BoundBox.YMin - BOARD_F_Y) < 0.002, board.BoundBox
    return board, [s for s in solids if not s.isSame(board)]


def board_check(board, populated, placement_envelope, land, pipe):
    assert abs(overlap(board, land) - land.Volume) < BOOLEAN_EPS, "unsupported land reserve"
    assert overlap(board, placement_envelope) < BOOLEAN_EPS
    assert overlap(board, pipe) < BOOLEAN_EPS

    pairs = []
    radius = 4.0
    vicinity = centered_box(2 * radius, 2 * radius, COVER_IN_Y - 1, BOARD_F_Y + 0.005)
    for shape in populated:
        if not vicinity.BoundBox.intersect(shape.BoundBox):
            continue
        volume = overlap(placement_envelope, shape)
        pipe_volume = overlap(pipe, shape)
        pairs.append({
            "bounds_xz_mm": [dims(i) for i in (
                shape.BoundBox.XMin, shape.BoundBox.XMax,
                shape.BoundBox.ZMin, shape.BoundBox.ZMax)],
            "LED_clearance_mm": dims(clearance(placement_envelope, shape)),
            "pipe_clearance_mm": dims(clearance(pipe, shape)),
            "LED_intersection_mm3": dims(volume),
            "pipe_intersection_mm3": dims(pipe_volume),
        })
    pairs.sort(key=lambda p: p["LED_clearance_mm"])

    # Report missing STEP geometry by reference and check where those package
    # centers are using KiCad's own position export.
    missing = set(re.findall(r"Could not add 3D model for ([^.]+)\.",
                             (WORK / "board-export.log").read_text()))
    omissions = {}
    with (WORK / "positions.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["Ref"] not in missing:
                continue
            distance = math.hypot(float(row["PosX"]) - PCB_CENTER[0],
                                  -float(row["PosY"]) - PCB_CENTER[1])
            omissions[row["Ref"]] = {"side": row["Side"], "center_distance_mm": dims(distance)}
    return {
        "board_FCu_Y_mm": dims(board.BoundBox.YMin),
        "land_reserve_xz_mm": [LAND_RESERVE_XZ] * 2,
        "land_reserve_supported_fraction": dims(overlap(board, land) / land.Volume),
        "LED_envelope_to_laminate_mm": dims(clearance(board, placement_envelope)),
        "pipe_to_laminate_mm": dims(clearance(board, pipe)),
        "local_population_clearances": pairs,
        "modelled_population_solid_count": len(populated),
        "missing_model_references": {ref: omissions.get(ref) for ref in sorted(missing)},
        "populated_step_excludes_DNP": True,
    }


def source_paths():
    sources = {f"mech/{file}": MECH / file for file in MECH_SOURCES.values()}
    sources.update({
        "mech/compass_datums.py": MECH / "compass_datums.py",
        BOARD.name: BOARD,
        "KiCad populated exchange": WORK / "populated-board.step",
        "KiCad populated positions": WORK / "positions.csv",
        "KiCad STEP export log": WORK / "board-export.log",
        "Bivar PLPC2-XXX rev F": WORK / "drawing.pdf",
        NAME + ".py": MECH / (NAME + ".py"),
    })
    for name in ("compass-led-section.svg", "probe-quick.py"):
        path = CHILD_STUDY / name
        if path.is_file():
            sources["child study/" + name] = path
    return sources


def cover_wall(original, cover):
    # An OCC solid cylinder witnessed through the actual full 1.6 mm panel
    # gives a conservative radial web bound to all nearby material boundaries.
    low = LENS_D / 2
    high = 12.0
    while high - low > 0.001:
        mid = (high + low) / 2
        witness = cylinder(2 * mid, COVER_OUT_Y, COVER_IN_Y)
        if witness.Volume - overlap(original, witness) <= BOOLEAN_EPS:
            low = mid
        else:
            high = mid
    removed = original.Volume - cover.Volume
    assert low > LENS_D / 2 and removed > 0 and len(cover.Solids) == 1
    return {
        "through_panel_thickness_mm": COVER_THICKNESS,
        "full_thickness_witness_radius_mm": dims(low),
        "minimum_radial_web_witnessed_mm": dims(low - LENS_D / 2),
        "removed_cover_volume_mm3": dims(removed),
        "post_cut_solid_count": len(cover.Solids),
    }


def read_inputs():
    sources = source_paths()
    hashes = {key: digest(path) for key, path in sources.items()}
    assert hashes[BOARD.name] == (WORK / "board.sha256").read_text().split()[0], (
        "PCB changed since export. Refresh read-only board inputs.")
    docs = {key: App.openDocument(str(MECH / file)) for key, file in MECH_SOURCES.items()}
    return sources, hashes, docs


def check_mechanics(cover, skin, flush, original, cable, device, core, pipe, led, envelope):
    mark = cylinder(MARK_WITNESS_D, SKIN_OUT_Y, COVER_OUT_Y)
    assert abs(overlap(skin, mark) - mark.Volume) < BOOLEAN_EPS, "silicone mark"
    assert overlap(skin, pipe) < BOOLEAN_EPS, "pipe intrudes into silicone"
    axial = {
        "flush_contact_skin": axial_intervals(skin),
        "icon_deboss_skin": axial_intervals(read_shape(original, "IconDeboss")),
        "key_trial_skin": axial_intervals(read_shape(cable, "FlangeSkin")),
        "cover_before_cut": axial_intervals(read_shape(flush, "Cover")),
    }
    assert all(axial[name] == [[dims(SKIN_OUT_Y), COVER_OUT_Y]]
               for name in ("flush_contact_skin", "icon_deboss_skin", "key_trial_skin"))
    assert axial["cover_before_cut"][0] == [COVER_OUT_Y, COVER_IN_Y]
    assert axial_intervals(cover) == [], "full through-cut at optical axis"

    beam = cylinder(MARK_WITNESS_D, VIEW_RAY_START_Y, SKIN_OUT_Y)
    projected_cable = {}
    for name in CABLE_PARTS:
        feature = read_shape(cable, name)
        projected_cable[name] = {
            "projection_clearance_mm": dims(clearance(beam, feature)),
            "projection_intersection_mm3": dims(overlap(beam, feature)),
            "pipe_clearance_mm": dims(clearance(pipe, feature)),
        }
        assert overlap(beam, feature) < BOOLEAN_EPS, name

    tray = read_shape(device, "Part__Feature003")
    neighbors = {"flange_tray": tray, **{
        f"target_{i}": read_shape(flush, f"Target{i}") for i in range(1, 5)}}
    # Contact and tray geometry must stay clear of both the stock part and LED.
    for shape in neighbors.values():
        assert overlap(pipe, shape) < BOOLEAN_EPS
        assert overlap(envelope, shape) < BOOLEAN_EPS
    assert overlap(cover, envelope) < BOOLEAN_EPS and overlap(pipe, led) < BOOLEAN_EPS

    return {
        "silicone": {
            "axial_intervals_y_mm": axial,
            "unchanged_full_thickness_over_mark_mm": SKIN_THICKNESS,
            "full_coverage_witness_diameter_mm": MARK_WITNESS_D,
            "pipe_intersection_mm3": dims(overlap(skin, pipe)),
        },
        "seated_cable": projected_cable,
        "mechanical_neighbors": {name: {
            "pipe_clearance_mm": dims(clearance(pipe, shape)),
            "LED_envelope_clearance_mm": dims(clearance(envelope, shape)),
        } for name, shape in neighbors.items()},
        "LED_body_to_cover_mm": dims(clearance(led, cover)),
        "pipe_to_LED_nominal_mm": dims(clearance(pipe, led)),
        "smooth_lens_and_shaft_to_cover_intersection_mm3": dims(overlap(core, cover)),
        "rib_press_fit_intersection_mm3": dims(overlap(pipe, cover)),
    }


def add_shape(doc, group, name, label, shape, color):
    obj = doc.addObject("Part::Feature", name)
    group.addObject(obj)
    obj.Label, obj.Shape = label, checked(shape, label)
    obj.addProperty("App::PropertyString", "TrialMaterial", "Section")
    obj.TrialMaterial = color
    return obj


def profile(shape):
    bounds = shape.BoundBox
    return {
        "solid_count": len(shape.Solids),
        "volume_mm3": dims(shape.Volume),
        "bounds_mm": [dims(a) for a in (
            bounds.XMin, bounds.XMax, bounds.YMin, bounds.YMax, bounds.ZMin, bounds.ZMax)],
    }


def prepare():
    sources, hashes, docs = read_inputs()
    flush = docs["flush"]
    original = read_shape(flush, "Cover")
    skin = read_shape(flush, "Skin")
    board, populated = board_geometry()
    core, pipe = pipe_model()
    tool = hole_tool(FLUSH_CSINK_DEPTH)
    cut = checked(original.cut(tool).removeSplitter(), "trial cover")
    drawing_cover = checked(original.cut(hole_tool(DRAWING_CSINK_DEPTH)), "drawing cut")
    shifted = core.copy()
    proud = FLUSH_CSINK_DEPTH - DRAWING_CSINK_DEPTH
    shifted.translate(V(0, -proud, 0))

    led = centered_box(LED_X, LED_Z, LED_TOP, LED_BOTTOM)
    mount = centered_box(LED_X, LED_Z, LED_BOTTOM, BOARD_F_Y)
    envelope = centered_box(LED_X, LED_Z, LED_TOP, BOARD_F_Y)
    land = centered_box(LAND_RESERVE_XZ, LAND_RESERVE_XZ, BOARD_F_Y, BOARD_F_Y + 0.02)

    mech_report = check_mechanics(cut, skin, flush, docs["skin"], docs["cable"],
                                  docs["device"], core, pipe, led, envelope)
    board_report = board_check(board, populated, envelope, land, pipe)
    wall_report = cover_wall(original, cut)
    assert overlap(core, cut) < BOOLEAN_EPS, "lens seating geometry"
    assert overlap(pipe, cut) > BOOLEAN_EPS, "rib interference should be visible"
    assert overlap(shifted, skin) > BOOLEAN_EPS, "drawing seat should intrude into skin"
    assert overlap(shifted, drawing_cover) < BOOLEAN_EPS, "drawing cone seat"

    doc = App.newDocument(NAME)
    doc.Label = "Compass status light — mechanical placement trial"
    full = doc.addObject("App::Part", "Complete")
    full.Label = "Complete optical parts and seated cable context"
    sect = doc.addObject("App::Part", "OpticalSection")
    sect.Label = "Optical axis section at X 14.90 mm"
    stock = add_shape(doc, full, "BivarPLPC2100", "Bivar PLPC2-100, clear polycarbonate", pipe, "pipe")
    stock.addProperty("App::PropertyString", "ManufacturerDrawing", "Source")
    stock.ManufacturerDrawing = DRAWING_URL
    stock.addProperty("App::PropertyString", "GeometryBasis", "Source")
    stock.GeometryBasis = "Rev F nominal inch callouts; rib width and lead-in estimated"
    entries = [
        ("SiliconeSkin", "Continuous silicone — saved flush-contact skin", skin, "skin"),
        ("TrialCover", "Rigid cover — trial bore and 60° lens seat", cut, "cover"),
        ("ProposedLED", "Proposed RGB LED body 2.20 × 2.00 × 0.84", led, "led"),
        ("MountAllowance", "0.085 mm mounting height allowance", mount, "mount"),
        ("Laminate", "Current board laminate — device coordinates", board, "board"),
        ("SeatedShell", "Seated magnetic cable head shell", read_shape(docs["cable"], "TrialShell"), "cable"),
        ("SeatedKey", "Seated upper key", read_shape(docs["cable"], "UpperKey"), "key"),
    ]
    for name, label, shape, color in entries:
        add_shape(doc, full, name, label, shape, color)

    # Keep the -X half so the cut faces the standard STEP viewer. Crop
    # a separate window around the seated cable and key in place.
    window = box(8.5, CENTER_X, -34, -19.75, -1.5, 13.5)
    cable_window = box(19.5, 25.3, -34, -22.0, -4.5, 13.5)
    section_parts = []
    for name, label, shape, color in [("StockPipe", stock.Label, pipe, "pipe"), *entries]:
        clip = shape.common(cable_window if name.startswith("Seated") else window)
        if clip.Solids:
            section_parts.append(add_shape(doc, sect, name + "Section", label, clip, color))
    assert len(section_parts) == len(entries) + 1
    doc.recompute()
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetInt("CountBackupFiles", 0)
    doc.saveAs(str(WORK / "prepared.FCStd"))
    assert {key: digest(path) for key, path in sources.items()} == hashes, "input changed during build"

    report = {
        "scope": "Mechanical placement trial only; no PCB release. Nominal rigid-body geometry.",
        "coordinate_frame": {"pcb_FCu_xy_mm": PCB_CENTER, "device_xz_mm": [CENTER_X, CENTER_Z],
                             "lens_faces": "-Y", "section_keeps": "-X from the optical axis"},
        "source_sha256": hashes,
        "manufacturer": {
            "part": "Bivar PLPC2-100", "drawing": DRAWING_URL, "revision": "F", "family": FAMILY_URL,
            "geometry": "1:1 nominal drawing reconstruction. Rib width, run, and lead-in are undimensioned approximations.",
            "pipe_length_mm": PIPE_LENGTH, "shaft_diameter_mm": SHAFT_D,
            "lens_diameter_mm": LENS_D, "lens_taper_length_mm": dims(LENS_TAPER),
            "rib_reference_diameter_mm": RIB_D, "recommend_panel_thickness_mm": [0.047 * INCH, 0.093 * INCH],
        },
        "axial_stack": {
            "skin_outer_Y_mm": dims(SKIN_OUT_Y), "lens_face_Y_mm": COVER_OUT_Y,
            "cover_inner_Y_mm": dims(COVER_IN_Y), "pipe_end_Y_mm": dims(COVER_OUT_Y + PIPE_LENGTH),
            "LED_body_mm": [LED_X, LED_Z, LED_HEIGHT], "LED_top_Y_mm": dims(LED_TOP),
            "LED_bottom_Y_mm": dims(LED_BOTTOM), "mount_allowance_mm": MOUNT_HEIGHT,
            "mechanical_gap_rounded_2p5_mm_pipe": dims(LED_TOP - COVER_OUT_Y - 2.50),
            "mechanical_gap_inch_derived_mm": dims(LED_TOP - COVER_OUT_Y - PIPE_LENGTH),
            "mechanical_gap_with_pipe_length_tolerance_only_mm": [
                dims(LED_TOP - COVER_OUT_Y - PIPE_LENGTH - DRAWING_THREE_DECIMAL_TOL),
                dims(LED_TOP - COVER_OUT_Y - PIPE_LENGTH + DRAWING_THREE_DECIMAL_TOL)],
        },
        "seat": {
            "through_diameter_mm": HOLE_D, "bore_limits_mm": [HOLE_D - HOLE_MINUS, HOLE_D + HOLE_PLUS],
            "included_angle_deg": CONE_ANGLE,
            "drawing_depth_mm": DRAWING_CSINK_DEPTH, "trial_lens_matched_depth_mm": dims(FLUSH_CSINK_DEPTH),
            "drawing_mouth_diameter_mm": dims(HOLE_D + 2 * HALF_SLOPE * DRAWING_CSINK_DEPTH),
            "trial_mouth_diameter_mm": LENS_D,
            "drawing_depth_lens_protrusion_mm": dims(proud),
            "drawing_cut_flush_core_intersection_mm3": dims(overlap(core, drawing_cover)),
            "drawing_cut_seated_core_skin_intersection_mm3": dims(overlap(shifted, skin)),
            "nominal_rib_diametral_interference_mm": dims(RIB_D - HOLE_D),
            "shaft_diametral_clearance_limits_mm": [
                dims(HOLE_D - HOLE_MINUS - SHAFT_D - DRAWING_THREE_DECIMAL_TOL),
                dims(HOLE_D + HOLE_PLUS - SHAFT_D + DRAWING_THREE_DECIMAL_TOL)],
            "assessment": "Catalog lens-matched nominal only. No positive worst-case gap after the full stack or qualified installation fit.",
        },
        "wall": wall_report,
        "mechanical": mech_report,
        "current_board": board_report,
        "native_verification_targets": {obj.Name: profile(obj.Shape)
                                        for obj in [*full.Group, *sect.Group]},
        "STEP_section_solid_count": sum(len(obj.Shape.Solids) for obj in section_parts),
        "unverified": [
            "Actual component, PCB and cover stack tolerances, rib deflection, seating force and retention.",
            "Land pattern, DNP footprint disposition, routing and build authorization.",
            "Optical output and viewing angle through actual silicone, and sealing.",
        ],
    }
    (WORK / FIT.name).write_text(json.dumps(report, indent=2) + "\n")



def build():
    import ImportGui

    report = json.loads((WORK / FIT.name).read_text())
    assert report["source_sha256"] == {key: digest(path) for key, path in source_paths().items()}
    doc = App.openDocument(str(WORK / "prepared.FCStd"))
    for obj in [*doc.Complete.Group, *doc.OpticalSection.Group]:
        obj.ViewObject.ShapeColor = COLORS[obj.TrialMaterial]
    doc.Complete.Visibility = False
    doc.OpticalSection.Visibility = True
    doc.recompute()
    view = Gui.activeDocument().activeView()
    view.setCameraOrientation(App.Rotation(V(0, 1, 0), V(0, 0, 1), V(1, -0.25, 0.15), "ZXY").Q)
    view.fitAll()
    staged_native = WORK / NATIVE.name
    staged_step = WORK / STEP.name
    doc.saveAs(str(staged_native))
    ImportGui.export(doc.OpticalSection.Group, str(staged_step))
    assert staged_native.stat().st_size > 1000 and staged_step.stat().st_size > 1000
    staged_native.replace(NATIVE)
    staged_step.replace(STEP)


def verify():
    report = json.loads((WORK / FIT.name).read_text())
    assert report["source_sha256"] == {key: digest(path) for key, path in source_paths().items()}
    reopened = App.openDocument(str(NATIVE))
    reopened.recompute()
    targets = report["native_verification_targets"]
    for name, expected in targets.items():
        got = profile(checked(reopened.getObject(name).Shape, name))
        assert got == expected, (name, got, expected)
    assert not reopened.Complete.Visibility and reopened.OpticalSection.Visibility
    step = checked(Part.read(str(STEP)), "reopened STEP")
    assert len(step.Solids) == report["STEP_section_solid_count"]
    section_volume = sum(obj.Shape.Volume for obj in reopened.OpticalSection.Group)
    assert abs(section_volume - step.Volume) < 0.01
    gap = clearance(reopened.BivarPLPC2100.Shape, reopened.ProposedLED.Shape)
    assert dims(gap) == report["axial_stack"]["mechanical_gap_inch_derived_mm"]
    assert not overlap(reopened.SiliconeSkin.Shape, reopened.BivarPLPC2100.Shape)
    report["cold_readback"] = {
        "native_path": str(NATIVE), "STEP_path": str(STEP),
        "native_sha256": digest(NATIVE), "STEP_sha256": digest(STEP),
        "native_checked_shape_count": len(targets), "STEP_valid_solid_count": len(step.Solids),
        "STEP_section_volume_error_mm3": dims(abs(section_volume - step.Volume)),
        "reopened_pipe_LED_gap_mm": dims(gap),
    }
    path = WORK / "verified-fit.json"
    path.write_text(json.dumps(report, indent=2) + "\n")
    path.replace(FIT)


mode = os.environ.get("COMPASS_LIGHT_MODE", "build")
try:
    {"prepare": prepare, "build": build, "verify": verify}[mode]()
    (WORK / (mode + ".log")).write_text("Completed successfully.\n")
except Exception:
    (WORK / (mode + ".log")).write_text(traceback.format_exc())
    os._exit(1)
os._exit(0)
