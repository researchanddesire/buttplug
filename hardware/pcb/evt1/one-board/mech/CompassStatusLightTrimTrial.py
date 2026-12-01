"""Trial a shorter dry end on the PLPC2-100 in the saved Compass section.

Build with FreeCAD's GUI offscreen, then reopen with COMPASS_LIGHT_TRIM_MODE=verify.
The stock trial remains the source for the lens seat, cover, board and skin.
"""

import hashlib
import json
import os
from pathlib import Path
import traceback

import FreeCAD as App
import Part


NAME = "CompassStatusLightTrimTrial"
MECH = Path(os.environ["COMPASS_LIGHT_MECH"]).resolve()
WORK = MECH.parent / "build" / "mech" / "status-light-trim"
BASE = MECH / "CompassStatusLightTrial.FCStd"
BASE_FIT = MECH / "CompassStatusLightTrial.fit.json"
NATIVE = MECH / f"{NAME}.FCStd"
STEP = MECH / f"{NAME}.step"
FIT = MECH / f"{NAME}.fit.json"

# Finished length from the original lens face to the reworked dry end, mm.
FINISHED_LENGTH = 2.20
FINISHED_LENGTH_TOLERANCE = 0.05
EPS = 1e-6
VECTOR = App.Vector


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def trim(shape, end_y):
    bounds = shape.BoundBox
    assert bounds.YMin < end_y < bounds.YMax
    keep = Part.makeBox(bounds.XLength + 2, end_y - bounds.YMin + 1,
                        bounds.ZLength + 2,
                        VECTOR(bounds.XMin - 1, bounds.YMin - 1, bounds.ZMin - 1))
    result = shape.common(keep).removeSplitter()
    assert result.isValid() and len(result.Solids) == len(shape.Solids) == 1
    assert abs(result.BoundBox.YMax - end_y) < EPS
    return result


def build():
    import FreeCADGui as Gui
    import ImportGui

    baseline = json.loads(BASE_FIT.read_text())
    assert sha(BASE) == baseline["cold_readback"]["native_sha256"]
    axes = baseline["axial_stack"]
    lens_y = axes["lens_face_Y_mm"]
    cut_y = lens_y + FINISHED_LENGTH
    assert cut_y - FINISHED_LENGTH_TOLERANCE > axes["cover_inner_Y_mm"]

    doc = App.openDocument(str(BASE))
    doc.Label = "Compass stock light guide with trimmed dry end"
    full_pipe = doc.getObject("BivarPLPC2100")
    section_pipe = doc.getObject("StockPipeSection")
    stock_volume = full_pipe.Shape.Volume
    full_pipe.Shape = trim(full_pipe.Shape, cut_y)
    section_pipe.Shape = trim(section_pipe.Shape, cut_y)
    for item in (full_pipe, section_pipe):
        item.Label = "Bivar PLPC2-100 trimmed to 2.20 mm"

    # The rework plane is beyond the cover. Check the assembled lens seat
    # and outer silicone using the saved source geometry.
    pipe = full_pipe.Shape
    led = doc.ProposedLED.Shape
    assert pipe.common(doc.SiliconeSkin.Shape).Volume < EPS
    gap = pipe.distToShape(led)[0]
    assert abs(gap - (axes["LED_top_Y_mm"] - cut_y)) < EPS
    report = {
        "scope": "Dry-end trim trial on the existing PLPC2-100 section",
        "baseline": {"native_sha256": sha(BASE), "fit_sha256": sha(BASE_FIT)},
        "provenance": baseline["manufacturer"],
        "pcb_FCu_xy_mm": baseline["coordinate_frame"]["pcb_FCu_xy_mm"],
        "trimmed_length_mm": FINISHED_LENGTH,
        "proposed_trim_tolerance_mm": FINISHED_LENGTH_TOLERANCE,
        "removed_volume_mm3": round(stock_volume - pipe.Volume, 6),
        "nominal_LED_gap_mm": round(gap, 6),
        "min_LED_gap_trim_tolerance_only_mm": round(gap - FINISHED_LENGTH_TOLERANCE, 6),
        "min_cut_depth_past_cover_inner_face_mm": round(
            cut_y - FINISHED_LENGTH_TOLERANCE - axes["cover_inner_Y_mm"], 6),
        "skin_thickness_mm": round(lens_y - axes["skin_outer_Y_mm"], 6),
        "stock_min_LED_gap_pipe_length_only_mm": axes[
            "mechanical_gap_with_pipe_length_tolerance_only_mm"][0],
        "unverified": ["Full stack tolerance and deformation", "Trim and polish capability",
                       "Press-fit retention", "Light output through production silicone", "Seal"],
    }
    doc.recompute()
    view = Gui.activeDocument().activeView()
    view.fitAll()
    staged_native, staged_step = WORK / NATIVE.name, WORK / STEP.name
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetInt("CountBackupFiles", 0)
    doc.saveAs(str(staged_native))
    ImportGui.export(doc.OpticalSection.Group, str(staged_step))
    assert staged_native.stat().st_size > 1000 and staged_step.stat().st_size > 1000
    staged_native.replace(NATIVE)
    staged_step.replace(STEP)
    (WORK / FIT.name).write_text(json.dumps(report, indent=2) + "\n")


def verify():
    report = json.loads((WORK / FIT.name).read_text())
    assert report["baseline"] == {"native_sha256": sha(BASE), "fit_sha256": sha(BASE_FIT)}
    doc = App.openDocument(str(NATIVE))
    doc.recompute()
    stock = App.openDocument(str(BASE))
    for obj in [*doc.Complete.Group, *doc.OpticalSection.Group]:
        assert obj.Shape.isValid() and len(obj.Shape.Solids) == 1, obj.Name
        if obj.Name not in ("BivarPLPC2100", "StockPipeSection"):
            reference = stock.getObject(obj.Name).Shape
            assert abs(reference.Volume - obj.Shape.Volume) < EPS, obj.Name
    gap = doc.BivarPLPC2100.Shape.distToShape(doc.ProposedLED.Shape)[0]
    assert round(gap, 6) == report["nominal_LED_gap_mm"]
    step = Part.read(str(STEP))
    assert step.isValid() and len(step.Solids) == len(doc.OpticalSection.Group)
    section_volume = sum(obj.Shape.Volume for obj in doc.OpticalSection.Group)
    assert abs(section_volume - step.Volume) < 0.01
    report["verified_native_sha256"] = sha(NATIVE)
    report["verified_step_sha256"] = sha(STEP)
    report["step_solid_count"] = len(step.Solids)
    verified = WORK / "verified-fit.json"
    verified.write_text(json.dumps(report, indent=2) + "\n")
    verified.replace(FIT)


WORK.mkdir(parents=True, exist_ok=True)
mode = os.environ.get("COMPASS_LIGHT_TRIM_MODE", "build")
try:
    {"build": build, "verify": verify}[mode]()
    (WORK / f"{mode}.log").write_text("Completed successfully.\n")
except Exception:
    (WORK / f"{mode}.log").write_text(traceback.format_exc())
    os._exit(1)
os._exit(0)
