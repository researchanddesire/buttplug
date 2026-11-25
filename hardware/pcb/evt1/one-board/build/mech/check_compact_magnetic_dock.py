import json
import math
from pathlib import Path

import FreeCAD as App
import Part

directory = Path("mech").resolve()
native_path = directory / "CompactMagneticDock.FCStd"
native = App.openDocument(str(native_path))
shell_parts = [native.Base, native.Lid, native.ServiceCover]
assert len(shell_parts) == 3
for obj in shell_parts:
    assert obj.Shape.isValid() and len(obj.Shape.Solids) == 1, obj.Name
front = native.Lid.Placement.Rotation.multVec(App.Vector(0, -1, 0))
opening_deg = math.degrees(math.atan2(front.z, -front.y))
assert abs(opening_deg - 105) < 0.01, opening_deg
plug_shapes = [obj.Shape for obj in native.Plug.Group]
hardware_shapes = [obj.Shape for obj in native.DockHardware.Group]
dock_shapes = [obj.Shape for obj in shell_parts] + plug_shapes + hardware_shapes
totals = {}
for name in ("CompactMagneticDock", "CompactMagneticDockClosed", "CompactMagneticCable"):
    shape = Part.read(str(directory / (name + ".step")))
    assert shape.isValid(), name
    solids = shape.Solids
    if name.startswith("CompactMagneticDock"):
        expected = [solid for item in dock_shapes for solid in item.Solids]
        assert len(solids) == len(expected), (name, len(solids), len(expected))
        expected_volume = sum(solid.Volume for solid in expected)
        volume = sum(solid.Volume for solid in solids)
        assert abs(expected_volume - volume) < 1e-4 * expected_volume, name
    else:
        expected_count = sum(len(shape.Solids) for shape in plug_shapes) + 6
        assert len(solids) == expected_count, (name, len(solids), expected_count)
    totals[name] = len(solids)
Path("build/mech/compact-magnetic-dock-readback.json").write_text(
    json.dumps({"native": str(native_path), "named_valid_dock_bodies": [o.Name for o in shell_parts],
                "step_solid_counts": totals}, indent=2) + "\n")
