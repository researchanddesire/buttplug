"""Negative-Z appearance half; STL already turned split-face down."""
HOLE_DIAMETER_MM = 3.3
HOLE_DEPTH_MM = 4.3
HOLE_CENTERS_XY_MM = [(-15.0, -14.0), (15.0, -14.0), (0.0, 55.0)]
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mech'))
from mockup_common import build_half, run_logged
run_logged('MockupHalfB', lambda: build_half('MockupHalfB', -1,
    HOLE_DIAMETER_MM, HOLE_DEPTH_MM, HOLE_CENTERS_XY_MM))
