"""FreeCAD fit trial for the keyed Compass cable head. Dimensions are mm.

From the canonical one-board directory, run with freecadcmd to stage
read-only inputs, run in the offscreen GUI for color STEP export, then run
with freecadcmd and COMPASS_CABLE_TRIAL_VERIFY=1 for a cold readback.
"""

from hashlib import sha256
import itertools
import json
import math
import os
from pathlib import Path
import traceback

import FreeCAD as App
import Part


MECH = Path(os.environ.get("COMPASS_CABLE_MECH", Path.cwd() / "mech"))
BUILD = MECH.parent / "build/mech/compass-magnetic-key-trial"
BASE = MECH / "CompassMagneticCable.FCStd"
BASE_FIT = MECH / "compass-magnetic-cable-fit.json"
NAME = "CompassMagneticCableKeyTrial"
V = App.Vector
EPS = 1e-5

# Device frame. +Y inserts the head. The product front faces -Y.
SEAT_Y = -25.90
FACE_Y = -26.40
BACK_Y = -33.90
PCB_Y = -31.00
PCB_THICKNESS = 0.80
LID_INSIDE_Y = -32.85
POCKET_FRONT_Y = -27.15
PCB_X_MIN, PCB_X_STEP, PCB_X_MAX = -16.5, -2.5, 24.0
PCB_Z_BOTTOM, PCB_Z_LEFT, PCB_Z_RIGHT = -18.5, -6.4, -5.2
BOARD_GAP = 0.25
SWITCH_SITES = ((-11.5, -14), (16.5, -14))
SWITCH_NAME = "KMR711NG ULC LFS (Y78B71124FP)"
SWITCH_BODY_XZ = (4.40, 3.00)
SWITCH_RESERVE_XZ = (4.90, 3.00)
SWITCH_HEIGHT = 2.50
SWITCH_MAX_HEIGHT = 2.70
SWITCH_HOUSING_MAX = 1.55
SWITCH_ACTUATOR_XZ = (2.11, 1.61)
SWITCH_MAKE = (0.10, 0.20, 0.30)
DIAPHRAGM_RADIUS = 2.50
DIAPHRAGM_THICKNESS = 0.30
DIAPHRAGM_TRAVEL = 0.36
PUSHER_LASH = 0.04
SWITCH_DEPRESSION_SHOWN = 0.30

POGO_NAME = "Mill-Max 0900-3-15-20-75-14-11-0"
PIN_X = (2, 8, 14, 20)
PIN_Z = -7.5
PIN_FREE_LENGTH = 0.217 * 25.4
PIN_LENGTH_TOLERANCE = 0.006 * 25.4
PIN_DIAMETER_TOLERANCE = 0.002 * 25.4
PIN_FIRST_TOUCH = PCB_Y + PIN_FREE_LENGTH - SEAT_Y
PIN_BODY_LENGTH = 0.106 * 25.4
PIN_COLLAR_DIAMETER = 0.072 * 25.4
PIN_TIP_DIAMETER = 0.042 * 25.4
PIN_MID_STROKE = 0.0275 * 25.4
PIN_MAX_STROKE = 0.055 * 25.4
NETS = ("GND", "USB D−", "USB D+", "5 V")

KEY_X = (19.5, 24.5)
KEY_TOE_Z = (20.10, 22.05)
KEY_TOE_Y = -23.10
WRONG_ANGLE, WRONG_X, WRONG_Z = 270, 9.0, 9.0
COLORS = {
    "shell": (0.18, 0.36, 0.57), "key": (0.96, 0.57, 0.13),
    "seal": (0.12, 0.68, 0.62), "plunger": (0.84, 0.86, 0.87),
    "rubber": (0.10, 0.19, 0.30), "metal": (0.71, 0.73, 0.77),
    "spring": (0.82, 0.59, 0.22), "magnet": (0.56, 0.59, 0.65),
    "skin": (0.45, 0.30, 0.58), "pcb": (0.12, 0.44, 0.29),
    "switch": (0.20, 0.23, 0.27),
}
KMR_SOURCE = "https://www.littelfuse.com/assetdocs/littelfuse-ck-tactile-kmr7-series-datasheet?assetguid=3f886e93-c59b-4ff0-b554-18b427e789cb"
POGO_SOURCE = "https://www.mill-max.com/sites/default/files/external/catalog/2021-02/023-028.pdf"


def log(message):
    with (BUILD / "run.log").open("a") as output:
        print(message, file=output, flush=True)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cylinder(radius, y0, y1, x, z):
    return Part.makeCylinder(radius, y1 - y0, V(x, y0, z), V(0, 1, 0))


def rectangle(x, z, sx, sz, y0, y1):
    return box(x - sx / 2, x + sx / 2, y0, y1, z - sz / 2, z + sz / 2)


def union(*shapes):
    return shapes[0].fuse(list(shapes[1:])).removeSplitter()


def overlap(a, b):
    return a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.0


def clearance(a, b):
    return round(a.distToShape(b)[0], 5)


def moved(shape, x=0.0, y=0.0, z=0.0):
    copy = shape.copy()
    copy.translate(V(x, y, z))
    return copy


def pose(shape, angle=WRONG_ANGLE, x=WRONG_X, y=0, z=WRONG_Z):
    copy = shape.copy()
    copy.rotate(V(11, SEAT_Y, PIN_Z), V(0, 1, 0), angle)
    copy.translate(V(x, y, z))
    return copy


def peel(shape, degrees):
    copy = shape.copy()
    copy.rotate(V(-29.94, -22.40, -11), V(0, 0, 1), -degrees)
    return copy


def stepped_board(y0, y1, allowance=0):
    polygon = [
        (PCB_X_MIN - allowance, PCB_Z_BOTTOM - allowance),
        (PCB_X_MAX + allowance, PCB_Z_BOTTOM - allowance),
        (PCB_X_MAX + allowance, PCB_Z_RIGHT + allowance),
        (PCB_X_STEP - allowance, PCB_Z_RIGHT + allowance),
        (PCB_X_STEP - allowance, PCB_Z_LEFT + allowance),
        (PCB_X_MIN - allowance, PCB_Z_LEFT + allowance),
    ]
    points = [V(x, y0, z) for x, z in polygon]
    return Part.Face(Part.makePolygon(points + points[:1])).extrude(V(0, y1-y0, 0))


def key_geometry():
    # A stiff bridge clears the face in the normal pose. Only its upper toe
    # advances towards the product. The root passes behind the right magnet.
    back = box(*KEY_X, -30.60, -28.55, -4.10, KEY_TOE_Z[1])
    front = box(*KEY_X, -28.65, -26.65, -0.95, KEY_TOE_Z[1])
    toe = box(*KEY_X, -28.75, KEY_TOE_Y, *KEY_TOE_Z)
    return union(back, front, toe), toe


def diaphragm(x, z, tip_y):
    # Single continuous silicone piece. The outer annulus sits in a
    # counterbore; the elevated center moves axially with the captive pusher.
    tip_radius, bore_radius = 0.82, 1.60
    profile = [
        (0, tip_y - DIAPHRAGM_THICKNESS), (tip_radius, tip_y - DIAPHRAGM_THICKNESS),
        (bore_radius, FACE_Y - DIAPHRAGM_THICKNESS),
        (DIAPHRAGM_RADIUS, FACE_Y - DIAPHRAGM_THICKNESS),
        (DIAPHRAGM_RADIUS, FACE_Y), (bore_radius, FACE_Y),
        (tip_radius, tip_y), (0, tip_y),
    ]
    points = [V(x+r, y, z) for r, y in profile]
    return Part.Face(Part.makePolygon(points + points[:1])).revolve(
        V(x, FACE_Y, z), V(0, 1, 0), 360)


def actuator(x, z):
    # Housing at the drawing maximum; lead ends include the nominal 4.60 mm
    # span, separately covered by the 4.90 mm reserved fit envelope.
    case = rectangle(x, z, *SWITCH_BODY_XZ, PCB_Y, PCB_Y + SWITCH_HOUSING_MAX)
    feet = [rectangle(x + sx * 2.05, z + sz * 0.8, 0.50, 0.60, PCB_Y, PCB_Y + 0.23)
            for sx, sz in itertools.product((-1, 1), repeat=2)]
    y_button = PCB_Y + SWITCH_HEIGHT - SWITCH_DEPRESSION_SHOWN
    button = cylinder(SWITCH_ACTUATOR_XZ[0]/2, PCB_Y + SWITCH_HOUSING_MAX,
                      y_button, x, z)
    transform = App.Matrix()
    transform.A33 = SWITCH_ACTUATOR_XZ[1] / SWITCH_ACTUATOR_XZ[0]
    transform.A34 = z * (1 - transform.A33)
    button = button.transformGeometry(transform)
    switch = union(case, button, *feet)
    reserve = rectangle(x, z, *SWITCH_RESERVE_XZ, PCB_Y, PCB_Y + SWITCH_MAX_HEIGHT)
    pusher = cylinder(0.57, y_button + 0.40, SEAT_Y - DIAPHRAGM_THICKNESS, x, z)
    compliance = cylinder(0.53, y_button, y_button + 0.40, x, z)
    return switch, reserve, pusher, compliance


def pogo(x, tip_y):
    base = cylinder(PIN_COLLAR_DIAMETER/2, PCB_Y, PCB_Y + 0.028*25.4, x, PIN_Z)
    barrel = cylinder(0.059*25.4/2, PCB_Y, PCB_Y + PIN_BODY_LENGTH, x, PIN_Z)
    plunger = cylinder(PIN_TIP_DIAMETER/2, PCB_Y + PIN_BODY_LENGTH - 0.10, tip_y, x, PIN_Z)
    return union(base, barrel, plunger)


def first_block(toe, fixed, angle=WRONG_ANGLE, x=WRONG_X, z=WRONG_Z):
    # Approach has fixed X, Z and orientation. Search from open to collision.
    low, high = 0.0, 5.0
    if overlap(pose(toe, angle, x, 0, z), fixed) <= EPS:
        return None
    assert overlap(pose(toe, angle, x, -high, z), fixed) <= EPS
    for _ in range(12):
        mid = (low + high) / 2
        if overlap(pose(toe, angle, x, -mid, z), fixed) > EPS:
            low = mid
        else:
            high = mid
    return round(high, 5)


def gap_on_axis(shape, x, z, radius, start_y, end_y):
    # First point the small circular actuator gauge reaches along +Y.
    contact = cylinder(radius, start_y, end_y, x, z).common(shape)
    assert contact.Solids, (x, z)
    return round(contact.BoundBox.YMin, 5)


BASE_FEATURES = (
    "FlangeSkin", "MetalBody", "MotorThermistorCap", "PocketedCover", "Housing",
    "Stops", "Boot", "Cable", "Magnet1", "Magnet2", "Keeper1", "Keeper2",
    *(f"Target{i}" for i in range(1, 5)), *(f"Pin{i}" for i in range(1, 5)),
)


def prepare_baseline():
    baseline = json.loads(BASE_FIT.read_text())
    assert digest(BASE) == baseline["native_sha256"]
    source = App.openDocument(str(BASE))
    for name in BASE_FEATURES:
        shape = source.getObject(name).Shape
        assert shape.isValid() and shape.Solids
        shape.exportBrep(str(BUILD / f"{name}.brep"))
    App.closeDocument(source.Name)
    (BUILD / "baseline-hash.txt").write_text(digest(BASE))


def model():
    baseline_hash = digest(BASE)
    baseline = json.loads(BASE_FIT.read_text())
    assert baseline_hash == baseline["native_sha256"] == (BUILD / "baseline-hash.txt").read_text()
    original = {name: Part.read(str(BUILD / f"{name}.brep")) for name in BASE_FEATURES}
    skin, cover, base_head = (original[name] for name in ("FlangeSkin", "PocketedCover", "Housing"))
    targets = [original[f"Target{i}"] for i in range(1, 5)]
    magnets = [original[f"Magnet{i}"] for i in range(1, 3)]
    keepers = [original[f"Keeper{i}"] for i in range(1, 3)]
    assert all(abs(target.BoundBox.YMin - SEAT_Y) < EPS for target in targets)

    key, toe = key_geometry()
    root_engagement = overlap(key, base_head)
    assert root_engagement > 5
    assert all(overlap(key, magnet) <= EPS for magnet in magnets)

    board = stepped_board(PCB_Y - PCB_THICKNESS, PCB_Y)
    # Keep a .40 mm radial wall and .40 mm rear web on the left magnet cup.
    magnet_cup = cylinder(1.95, -28.70, -26.39, -8, -9)
    cavity = stepped_board(BACK_Y - 0.10, POCKET_FRONT_Y, BOARD_GAP).cut(magnet_cup)
    lid = stepped_board(BACK_Y, LID_INSIDE_Y, 0.10)
    lead_channel = Part.makeCylinder(1.0, 16.6, V(-33.0, -29.95, -15), V(1, 0, 0))
    shell = base_head.cut([key, cavity, lead_channel])
    shell = shell.cut([cylinder(1.10, PCB_Y - 0.01, -27.02, x, PIN_Z) for x in PIN_X])
    diaphragms, free_caps, switches, reserves, pushers, pads = [], [], [], [], [], []
    for x, z in SWITCH_SITES:
        shell = shell.cut([cylinder(1.60, POCKET_FRONT_Y - 0.05, FACE_Y + 0.01, x, z),
                           cylinder(DIAPHRAGM_RADIUS, FACE_Y - DIAPHRAGM_THICKNESS,
                                    FACE_Y + 0.01, x, z)])
        diaphragms.append(diaphragm(x, z, SEAT_Y))
        free_caps.append(diaphragm(x, z, SEAT_Y + DIAPHRAGM_TRAVEL))
        switch, reserve, pusher, pad = actuator(x, z)
        switches.append(switch)
        reserves.append(reserve)
        pushers.append(pusher)
        pads.append(pad)
    shell = shell.removeSplitter()

    seated_pins = [pogo(x, SEAT_Y) for x in PIN_X]
    free_pins = [pogo(x, SEAT_Y + PIN_FIRST_TOUCH) for x in PIN_X]
    all_internal = [board, lid, *magnets, *reserves, *seated_pins, *diaphragms, *pushers, *pads]
    assert len(shell.Solids) == 1 and shell.isValid(), "Head shell must remain a single solid"
    for i, item in enumerate(all_internal):
        assert overlap(item, shell) <= EPS, ("Internal/shell clash", i, overlap(item, shell))
        assert overlap(item, key) <= EPS, ("Internal/key clash", i)
    for i, switch in enumerate(reserves):
        assert overlap(switch, board) <= EPS
        for part in [*magnets, *seated_pins, *reserves[:i], *reserves[i+1:]]:
            assert overlap(switch, part) <= EPS
    assert all(clearance(pin, target) == 0 for pin, target in zip(seated_pins, targets))
    assert all(overlap(pin, target) <= EPS for pin, target in zip(seated_pins, targets))
    assert all(clearance(cap, skin) == 0 and overlap(cap, skin) <= EPS for cap in diaphragms)
    log("Verified packaging, seated contacts and both diaphragm lands")

    button_gauges = [cylinder(5.0, BACK_Y - 15, SEAT_Y, x, 0) for x in (-17, -9)]
    rigid_head = Part.makeCompound([shell, key, original["Stops"], original["Boot"]])
    assert all(overlap(gauge, rigid_head) <= EPS for gauge in button_gauges)
    trials = []
    for retreat in (10, 6, 3, 1, 0.55, PIN_FIRST_TOUCH, 0.36, 0.30, 0.20, 0.10, 0.02, 0):
        housing_overlap = overlap(moved(rigid_head, y=-retreat), skin)
        assert housing_overlap <= EPS, ("Attach", retreat, housing_overlap)
        pinch = max(0, DIAPHRAGM_TRAVEL - retreat)
        trials.append({"retreat_mm": round(retreat, 5), "rigid_overlap_mm3": round(housing_overlap, 6),
                       "pogo_compression_mm": round(max(0, PIN_FIRST_TOUCH - retreat), 5),
                       "actuator_input_after_lash_mm": round(max(0, pinch - PUSHER_LASH), 5)})
    release = []
    for deg in (0, .10, .20, .25, .35, .45, .50, .60, .75, 1, 3, 5, 10, 15, 20, 25, 30):
        collision = overlap(peel(rigid_head, deg), skin)
        assert collision <= EPS, ("Peel", deg, collision)
        release.append({"degrees": deg, "rigid_overlap_mm3": round(collision, 6),
                        "free_pin_to_target_mm": [clearance(peel(pin, deg), target)
                                                  for pin, target in zip(free_pins, targets)],
                        "available_pusher_input_mm": [
                            round(max(0, peel(cap, deg).BoundBox.YMax - SEAT_Y - PUSHER_LASH), 5)
                            for cap in free_caps]})
    assert any(r["free_pin_to_target_mm"][3] > 0 and r["free_pin_to_target_mm"][0] == 0 for r in release)
    log("Verified straight attachment and right peel samples")

    known = {"angle_deg": WRONG_ANGLE, "offset_xz_mm": [WRONG_X, WRONG_Z]}
    outer_stop = first_block(toe, skin)
    rigid_stop = first_block(toe, cover)
    assert outer_stop > rigid_stop > PIN_FIRST_TOUCH + PIN_LENGTH_TOLERANCE, (outer_stop, rigid_stop)
    wrong_free_pin = pose(free_pins[0], y=-PIN_FIRST_TOUCH)
    assert clearance(wrong_free_pin, targets[3]) == 0
    assert overlap(pose(base_head, y=-PIN_FIRST_TOUCH), skin) <= EPS
    wrong_visual_retreat = outer_stop + 0.025
    known.update({
        "baseline_wrong_net_pair": ["head GND", "plug 5 V"],
        "baseline_free_tip_gap_at_first_touch_mm": clearance(wrong_free_pin, targets[3]),
        "new_toe_overlap_at_nominal_first_metal_plane_mm3": round(overlap(pose(toe, y=-PIN_FIRST_TOUCH), skin), 5),
        "new_toe_overlap_with_rigid_cover_at_nominal_first_metal_plane_mm3":
            round(overlap(pose(toe, y=-PIN_FIRST_TOUCH), cover), 5),
        "first_contact_retreat_skin_mm": outer_stop,
        "first_contact_retreat_rigid_cover_mm": rigid_stop,
        "tip_gap_at_skin_stop_mm": round(outer_stop - PIN_FIRST_TOUCH, 5),
        "tip_gap_at_rigid_backstop_mm": round(rigid_stop - PIN_FIRST_TOUCH, 5),
        "tip_gap_at_rigid_backstop_with_pogo_length_tolerance_only_mm":
            round(rigid_stop - PIN_FIRST_TOUCH - PIN_LENGTH_TOLERANCE, 5),
        "shown_retreat_mm": wrong_visual_retreat,
    })
    nearby = []
    for angle, x, z in itertools.product((265, 270, 275), (8.5, 9, 9.5), (8.5, 9, 9.5)):
        trial_gnd = pose(free_pins[0], angle, x, -PIN_FIRST_TOUCH, z)
        if clearance(trial_gnd, targets[3]) > EPS:
            continue
        volume = overlap(pose(toe, angle, x, -(PIN_FIRST_TOUCH + PIN_LENGTH_TOLERANCE), z), cover)
        assert volume > EPS, (angle, x, z)
        nearby.append([angle, x, z, round(volume, 5)])
    retained = [row for row in baseline["wrong_pin_alignment_cases"]
                if row["guide_overlap_at_first_metal_plane_mm3"] > EPS]
    log("Verified wrong-pose block against saved skin and rigid cover")

    switch_to_magnet = [min(clearance(s, m) for m in magnets) for s in reserves]
    magnet_to_board = [clearance(board, magnet) for magnet in magnets]
    # Linear interpolation between the two catalog nominal force points.
    four_pogo_estimate = 4 * (25 + (60 - 25) * PIN_FIRST_TOUCH / PIN_MID_STROKE) * 0.00980665
    fit = {
        "accepted_sources": {"native_sha256": baseline_hash, "fit_sha256": digest(BASE_FIT)},
        "pcb": {
            "component_face_y_mm": PCB_Y, "thickness_mm": PCB_THICKNESS,
            "perimeter_device_xz_mm": [[PCB_X_MIN, PCB_Z_BOTTOM], [PCB_X_MAX, PCB_Z_BOTTOM],
                [PCB_X_MAX, PCB_Z_RIGHT], [PCB_X_STEP, PCB_Z_RIGHT],
                [PCB_X_STEP, PCB_Z_LEFT], [PCB_X_MIN, PCB_Z_LEFT]],
            "mapping": "x_PCB = 100 - X, y_PCB = 60 - Z",
            "left_step_to_button_relief_z_mm": 0.75,
            "nominal_side_clearance_mm": BOARD_GAP,
            "pcb_rear_to_lid_mm": round(PCB_Y-PCB_THICKNESS-LID_INSIDE_Y, 5),
            "bare_pcb_face_to_pocket_roof_mm": round(POCKET_FRONT_Y-PCB_Y, 5),
            "pcb_face_to_left_magnet_cup_mm": 2.30,
            "board_to_magnet_mm": magnet_to_board,
            "switch_keepout_xz_mm": [8.0, 7.0],
        },
        "switches": {
            "mpn": SWITCH_NAME, "source": KMR_SOURCE,
            "axes_device_xz_mm": SWITCH_SITES,
            "axes_pcb_xy_mm": [(100-x, 60-z) for x, z in SWITCH_SITES],
            "drawing_free_height_mm": [2.30, 2.70], "drawing_lead_span_mm": 4.60,
            "lead_span_fitted_reserve_mm": SWITCH_RESERVE_XZ[0],
            "max_depth_mm": SWITCH_RESERVE_XZ[1], "oval_button_xz_mm": SWITCH_ACTUATOR_XZ,
            "operating_force_n": [0.90, 1.20, 1.50], "electrical_make_travel_mm": SWITCH_MAKE,
            "min_reserve_to_magnets_mm": switch_to_magnet,
            "reserve_to_general_pocket_roof_mm": round(POCKET_FRONT_Y - PCB_Y - SWITCH_MAX_HEIGHT, 5),
            "actuator_land_diameter_mm": 2*DIAPHRAGM_RADIUS,
            "actuator_through_bore_diameter_mm": 3.20,
            "actuator_bond_annulus_radial_width_mm": 0.90,
            "diaphragm_thickness_mm": DIAPHRAGM_THICKNESS,
            "free_diaphragm_tip_y_mm": SEAT_Y + DIAPHRAGM_TRAVEL, "loaded_tip_y_mm": SEAT_Y,
            "nominal_pusher_lash_mm": PUSHER_LASH,
            "seated_input_after_lash_mm": round(DIAPHRAGM_TRAVEL-PUSHER_LASH, 5),
            "nominal_switch_depression_shown_mm": SWITCH_DEPRESSION_SHOWN,
            "free_height_compensation_needed": "Individually gauge/trim transfer stack to establish lash. Switch free height alone varies ±0.20 mm. Hard housing stops and compliant axial pads model the intent; compression, safe overtravel and held-load limits need measurement.",
        },
        "contacts": {
            "mpn": POGO_NAME, "source": POGO_SOURCE, "base_y_mm": PCB_Y,
            "base_to_head_face_mm": round(FACE_Y-PCB_Y, 5),
            "base_to_own_target_mm": round(SEAT_Y-PCB_Y, 5), "free_height_mm": PIN_FREE_LENGTH,
            "height_tolerance_mm": PIN_LENGTH_TOLERANCE, "nominal_compression_mm": round(PIN_FIRST_TOUCH, 5),
            "stroke_with_pin_length_tolerance_only_mm": [
                round(PIN_FIRST_TOUCH - PIN_LENGTH_TOLERANCE, 5),
                round(PIN_FIRST_TOUCH + PIN_LENGTH_TOLERANCE, 5)],
            "base_diameter_nominal_mm": PIN_COLLAR_DIAMETER,
            "max_base_diameter_mm": PIN_COLLAR_DIAMETER + PIN_DIAMETER_TOLERANCE,
            "base_to_bore_min_radial_clearance_mm": round(1.10-(PIN_COLLAR_DIAMETER+PIN_DIAMETER_TOLERANCE)/2, 5),
            "catalog_mid_and_max_stroke_mm": [PIN_MID_STROKE, PIN_MAX_STROKE],
            "seated_gaps_mm": [clearance(pin, target) for pin, target in zip(seated_pins, targets)],
        },
        "retention": {
            "magnet_to_keeper_nominal_gaps_mm": [clearance(m, k) for m, k in zip(magnets, keepers)],
            "two_switch_operating_force_nominal_and_max_n": [2.40, 3.00],
            "four_pogo_nominal_interpolated_force_n": round(four_pogo_estimate, 2),
            "nominal_switch_plus_pogo_force_estimate_n": round(2.40 + four_pogo_estimate, 2),
            "scope": "Estimate excludes diaphragm, moment balance and tolerances. No magnet pull or retained engagement is credited.",
        },
        "key": {"toe_x_bounds_mm": KEY_X, "toe_z_bounds_mm": KEY_TOE_Z,
                "toe_tip_y_mm": KEY_TOE_Y, "root_interlock_volume_mm3": round(root_engagement, 5),
                "nominal_toe_to_skin_mm": clearance(toe, skin)},
        "button_access": {"axial_gauge_diameter_mm": 10, "centers_device_xz_mm": [[-17, 0], [-9, 0]],
                          "clearance_mm": [clearance(gauge, rigid_head) for gauge in button_gauges]},
        "seating_land_y_mm": [gap_on_axis(skin, x, z, .80, -26.20, -25.60) for x,z in SWITCH_SITES],
        "known_wrong_pose": known,
        "nearby_wrong_pose_tests": {"columns": ["rotation_deg", "X_mm", "Z_mm", "rigid_overlap_mm3"],
                                    "tests_with_wrong_alignment": nearby},
        "baseline_guide_blocks_retained": len(retained),
        "aligned_attach_samples": trials, "right_peel_samples": release,
        "limits": "Sampled rigid, axial and single-pivot poses. Upper bridge is a trial; load, bending and real capture remain unqualified. Only bare board outline and selected envelopes are modeled. Bonded caps, rear closure, pogo seals and wire exit are mechanical proposals. Test force balance, maintained actuation, powered sequencing and sealing on hardware.",
    }
    return original, key, board, lid, shell, switches, diaphragms, pushers, pads, seated_pins, free_pins, fit


def part(doc, group, name, label, shape, color):
    assert shape.isValid() and shape.Solids, name
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label = label
    obj.ViewObject.ShapeColor = COLORS[color]
    group.addObject(obj)
    return obj


def export_step(ImportGui, objects, name):
    stage = BUILD / f"{name}.step"
    ImportGui.export(objects, str(stage))
    output = Part.read(str(stage))
    solids = [s for obj in objects for s in obj.Shape.Solids]
    assert output.isValid() and len(output.Solids) == len(solids), (name, len(output.Solids), len(solids))
    expected = sorted(s.Volume for s in solids)
    actual = sorted(s.Volume for s in output.Solids)
    differences = [abs(a-b) for a,b in zip(actual, expected)]
    log(f"{name}: {len(actual)} solids, max STEP volume difference {max(differences):.5f} mm³")
    assert all(delta < max(.20, volume * .0002) for delta, volume in zip(differences, expected)), (
        name, [(round(v, 4), round(d, 5)) for v,d in zip(expected, differences) if d >= .20])
    final = MECH / stage.name
    os.replace(stage, final)
    return final


def assembly():
    import ImportGui

    (original, key, board, lid, shell, switches, diaphragms,
     pushers, pads, seated, free, fit) = model()
    doc = App.newDocument(NAME)
    doc.Label = "Compass magnetic cable · keyed seat trial"
    plug = doc.addObject("App::Part", "DeviceReference")
    head = doc.addObject("App::Part", "TrialHead")
    plug.Label = "Accepted flush product interface"
    head.Label = "Trial head · upper hard key · dual sealed seat actuators"
    plugs = []
    for name, label, color in (
        ("FlangeSkin", "Existing silicone flange", "skin"),
        ("MetalBody", "Existing metal body", "metal"),
        ("MotorThermistorCap", "Existing nose cap", "metal"),
        *((f"Target{i}", f"CT{i} {net} · flush land", "spring") for i, net in enumerate(NETS, 1)),
    ):
        plugs.append(part(doc, plug, name, label, original[name], color))
    cover = part(doc, plug, "RigidBackstop", "Rigid cover behind silicone · wrong-pose backstop",
                 original["PocketedCover"], "metal")
    cover.Visibility = False
    shell_obj = part(doc, head, "TrialShell", "Head shell · original guides and right peel tab", shell, "shell")
    lid_obj = part(doc, head, "RearLid", "Rear access lid envelope", lid, "shell")
    key_obj = part(doc, head, "UpperKey", "Rigid upper bridge and stop toe", key, "key")
    head_objects = [shell_obj, lid_obj, key_obj]
    for name, label, color in (
        ("Stops", "Existing three nominal seat stops", "rubber"),
        ("Boot", "Existing strain-relief boot", "rubber"),
        ("Cable", "Existing cord stub", "rubber"),
        ("Magnet1", "Left buried magnet envelope", "magnet"),
        ("Magnet2", "Right buried magnet envelope", "magnet"),
    ):
        head_objects.append(part(doc, head, name, label, original[name], color))
    board_obj = part(doc, head, "BoardEnvelope", "Stepped 0.8 mm PCB envelope", board, "pcb")
    interior = [key_obj, *head_objects[-2:], board_obj]
    head_objects.append(board_obj)
    for index, (switch, cap, pusher, pad) in enumerate(zip(switches, diaphragms, pushers, pads), 1):
        for suffix, label, shape, color in (
            ("Switch", SWITCH_NAME, switch, "switch"),
            ("Seal", "Bonded silicone diaphragm", cap, "seal"),
            ("Pusher", "Guided transfer pin", pusher, "plunger"),
            ("Pad", "Compliant axial foot", pad, "seal"),
        ):
            obj = part(doc, head, f"Seat{index}{suffix}", f"Seat {index} · {label}", shape, color)
            head_objects.append(obj)
            interior.append(obj)
    pins = [part(doc, head, f"Pogo{i}", f"{net} · {POGO_NAME}", pin, "spring")
            for i, (net, pin) in enumerate(zip(NETS, seated), 1)]
    head_objects.extend(pins)
    interior.extend(pins)

    baseline_group = doc.addObject("App::Part", "AcceptedHead")
    baseline_group.Label = "Accepted head · show this group and hide Trial Head for comparison"
    for name in ("Housing", "Stops", "Boot", "Cable", *(f"Pin{i}" for i in range(1, 5))):
        color = "shell" if name == "Housing" else "spring" if name.startswith("Pin") else "rubber"
        part(doc, baseline_group, f"Accepted{name}", f"Accepted {name}", original[name], color)
    baseline_group.Visibility = False
    trial_settings = doc.addObject("App::FeaturePython", "TrialDatums")
    trial_settings.Label = "Trial pose and fit dimensions"
    for name, value in (
        ("DeviceSeatY", SEAT_Y), ("PCBComponentY", PCB_Y), ("PogoCompression", PIN_FIRST_TOUCH),
        ("KnownWrongBodyGap", fit["known_wrong_pose"]["tip_gap_at_rigid_backstop_mm"]),
    ):
        trial_settings.addProperty("App::PropertyFloat", name, "Fit in mm")
        setattr(trial_settings, name, value)

    App.ParamGet("User parameter:BaseApp/Preferences/Mod/Import").SetInt("ImportMode", 0)
    doc.recompute()
    native = MECH / f"{NAME}.FCStd"
    doc.saveAs(str(native))
    log(f"Saved {native}")
    assembled_step = export_step(ImportGui, plugs + head_objects, NAME)
    interior_step = export_step(ImportGui, interior, NAME + "Packaging")
    photos = doc.addObject("App::Part", "PosePreview")
    peel_shapes = {obj.Name: free_pin for obj, free_pin in zip(pins, free)}
    poses = []
    for obj in head_objects:
        color = next(color for color, rgb in COLORS.items()
                     if max(abs(a-b) for a,b in zip(obj.ViewObject.ShapeColor, rgb)) < .01)
        shape = peel_shapes.get(obj.Name, obj.Shape)
        poses.append(part(doc, photos, f"Peel{obj.Name}", obj.Label, peel(shape, 25), color))
    peel_step = export_step(ImportGui, plugs + poses, NAME + "Peel")
    for obj in poses:
        doc.removeObject(obj.Name)
    doc.removeObject(photos.Name)
    wrong_group = doc.addObject("App::Part", "WrongApproach")
    wrong_group.Label = "270° and +9 X / +9 Z · just before upper toe touches"
    wrong_objects = []
    retreat = fit["known_wrong_pose"]["shown_retreat_mm"]
    for obj, color in ((shell_obj, "shell"), (key_obj, "key"), (lid_obj, "shell")):
        wrong_objects.append(part(doc, wrong_group, f"Wrong{obj.Name}", obj.Label,
                                  pose(obj.Shape, y=-retreat), color))
    for i, pin in enumerate(free, 1):
        wrong_objects.append(part(doc, wrong_group, f"WrongPogo{i}", NETS[i-1],
                                  pose(pin, y=-retreat), "spring"))
    wrong_step = export_step(ImportGui, plugs + wrong_objects, NAME + "Blocked")

    base_wrong_group = doc.addObject("App::Part", "AcceptedWrongApproach")
    base_wrong_group.Label = "Accepted head · wrong pose at first nominal GND-to-5 V touch"
    base_wrong_objects = [
        part(doc, base_wrong_group, "BaseWrongHousing", "Accepted head · no early guide stop",
             pose(original["Housing"], y=-PIN_FIRST_TOUCH), "shell")]
    for i, pin in enumerate(free, 1):
        base_wrong_objects.append(part(doc, base_wrong_group, f"BaseWrongPogo{i}", NETS[i-1],
                                       pose(pin, y=-PIN_FIRST_TOUCH), "spring"))
    base_wrong_step = export_step(ImportGui, plugs + base_wrong_objects, NAME + "AcceptedWrong")
    for group in (wrong_group, base_wrong_group):
        group.Visibility = False
    doc.recompute()
    doc.save()
    log("Saved labeled comparison states")
    App.closeDocument(doc.Name)

    fit["output_sha256"] = {p.name: digest(p) for p in (
        native, assembled_step, interior_step, peel_step, wrong_step, base_wrong_step)}
    (BUILD / "exported-fit.json").write_text(json.dumps(fit, indent=2) + "\n")
    for backup in MECH.glob(f"{NAME}.*.FCBak"):
        backup.replace(BUILD / backup.name)
    log("Completed color STEP exports and exchange readback")


def verify_saved():
    fit = json.loads((BUILD / "exported-fit.json").read_text())
    for filename, value in fit["output_sha256"].items():
        assert digest(MECH / filename) == value
    reopened = App.openDocument(str(MECH / f"{NAME}.FCStd"))
    names = ("TrialShell", "UpperKey", "BoardEnvelope", "Seat1Seal", "Seat2Seal",
             "Seat1Switch", "Seat2Switch", "Pogo1", "Pogo4", "WrongUpperKey")
    assert all(reopened.getObject(name).Shape.isValid() and reopened.getObject(name).Shape.Solids
               for name in names)
    assert all(clearance(reopened.getObject(f"Pogo{i}").Shape, reopened.getObject(f"Target{i}").Shape) == 0
               for i in range(1, 5))
    App.closeDocument(reopened.Name)
    assert fit["accepted_sources"]["native_sha256"] == digest(BASE)
    assert fit["accepted_sources"]["fit_sha256"] == digest(BASE_FIT)
    fit["saved_native_readback"] = {"validated_solid_objects": names, "nominal_contacts": 4}
    (MECH / "compass-magnetic-cable-key-trial-fit.json").write_text(json.dumps(fit, indent=2) + "\n")
    log("Completed saved-native readback")


BUILD.mkdir(parents=True, exist_ok=True)
try:
    if App.GuiUp:
        (BUILD / "run.log").write_text("")
        assembly()
    elif os.environ.get("COMPASS_CABLE_TRIAL_VERIFY") == "1":
        verify_saved()
    else:
        prepare_baseline()
        *_, fit = model()
        (BUILD / "fit-check.json").write_text(json.dumps(fit, indent=2) + "\n")
except Exception:
    log(traceback.format_exc())
    os._exit(1)
os._exit(0)
