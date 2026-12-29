"""Convert a downloaded STEP model to the STL name the OpenSCAD files expect.

Run with the Python that ships with FreeCAD:
  "C:/Program Files/FreeCAD 1.1/bin/python.exe" step_to_stl.py "<download>.step" "<name>.stl"

Only the names in MODELS are accepted, the size is checked, and an existing STL is never overwritten.
The STL is written next to this script.
"""
import sys
from pathlib import Path

# STL name: size in mm along x, y, z
MODELS = {
    "hubmotor_quinder.stl": (200.1, 230.8, 230.7),
    "hubmotor_quinder_ring_left.stl": (2.0, 24.0, 24.0),
    "hubmotor_quinder_ring_right.stl": (2.0, 24.0, 24.0),
    "tire_4.8_4.00-8.stl": (95.0, 394.0, 394.0),
    "wheelbarrow_wheel_4.8_4.00-8.stl": (99.0, 394.0, 394.0),
    "Nema34 5_1 Reducer.stl": (86.0, 130.0, 86.0),
    "UCFL-207.stl": (44.4, 161.0, 90.0),
}
SIZE_TOLERANCE = 2.0  # mm
MESH_DEVIATION = 0.1  # mm


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in MODELS:
        sys.exit(__doc__ + "\nNames:\n  " + "\n  ".join(MODELS))
    source, name = Path(sys.argv[1]), sys.argv[2]
    target = Path(__file__).resolve().parent / name
    if not source.is_file():
        sys.exit(f"Not found: {source}")
    if target.exists():
        sys.exit(f"Already there, not overwritten: {target}")

    import FreeCAD  # noqa: F401  (must be loaded before Part and MeshPart)
    import MeshPart
    import Part

    mesh = MeshPart.meshFromShape(Shape=Part.read(str(source)), LinearDeflection=MESH_DEVIATION,
                                  AngularDeflection=0.3)
    box = mesh.BoundBox
    size = (box.XLength, box.YLength, box.ZLength)
    if any(abs(a - b) > SIZE_TOLERANCE for a, b in zip(size, MODELS[name])):
        sys.exit(f"Size {[round(v, 1) for v in size]} does not match {name} {list(MODELS[name])}: "
                 "wrong model, several models in one file, or turned. Nothing written.")
    mesh.write(str(target))
    print(f"Written: {target}, size {[round(v, 1) for v in size]}")


if __name__ == "__main__":
    main()
