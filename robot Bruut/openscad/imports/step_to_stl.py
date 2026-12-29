"""Convert a downloaded STEP model to the STL name the OpenSCAD files expect.

Run with the Python that ships with FreeCAD:
  "C:/Program Files/FreeCAD 1.1/bin/python.exe" step_to_stl.py "<download>.step" "<name>.stl"

Only the names in MODELS are accepted, the size is checked, and an existing STL is never overwritten.
If the file holds several models, the one with the right size is picked, turned and moved to the expected position.
The STL is written next to this script.
"""
import sys
from pathlib import Path

# STL name: (size in mm along x, y, z), (lowest x, y, z of the model)
MODELS = {
    "hubmotor_quinder.stl": ((200.1, 230.8, 230.7), (-5.1, -115.4, -115.4)),
    "hubmotor_quinder_ring_left.stl": ((2.0, 24.0, 24.0), (29.0, -12.0, -12.0)),
    "hubmotor_quinder_ring_right.stl": ((2.0, 24.0, 24.0), (165.0, -12.0, -12.0)),
    "tire_4.8_4.00-8.stl": ((95.0, 394.0, 394.0), (-47.5, -197.0, -197.0)),
    "wheelbarrow_wheel_4.8_4.00-8.stl": ((99.0, 394.0, 394.0), (-49.5, -197.0, -197.0)),
    "Nema34 5_1 Reducer.stl": ((86.0, 130.0, 86.0), (-61.4, -33.0, -88.9)),
    "UCFL-207.stl": ((44.4, 161.0, 90.0), (-19.0, -80.5, -45.0)),
    "nema34_34hs59_closed_loop.stl": ((85.8, 186.9, 209.4), (-42.9, -143.9, -172.4)),
    "jaw_coupling_d45l66_16x20.stl": ((45.0, 45.0, 66.0), (-22.5, -22.5, -33.0)),
    "jaw_coupling_d20l25_5x8.stl": ((20.6, 20.0, 24.1), (-10.0, -10.0, -12.1)),
}
SIZE_TOLERANCE = 1.0  # mm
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

    import FreeCAD  # must be loaded before Part and MeshPart
    import MeshPart
    import Part

    want_size, want_min = MODELS[name]

    def measure(shape):
        # The bounding box of the mesh is exact, that of the shape can be too large.
        mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=MESH_DEVIATION, AngularDeflection=0.3)
        box = mesh.BoundBox
        return mesh, (box.XLength, box.YLength, box.ZLength), (box.XMin, box.YMin, box.ZMin)

    def fits(size):
        return all(abs(a - b) <= SIZE_TOLERANCE for a, b in zip(size, want_size))

    whole = Part.read(str(source))
    parts = [whole] + (list(whole.SubShapes) if whole.ShapeType == "Compound" else [])
    sizes = [measure(part)[1] for part in parts]
    # Whole file first, then the parts inside; as drawn first, then turned 90 degrees.
    for axis in (None, (1, 0, 0), (0, 1, 0), (0, 0, 1)):
        for part, size in zip(parts, sizes):
            if axis is None:
                turned = part
                if not fits(size):
                    continue
            else:
                # Cheap check first: the three sizes must match in some order.
                if any(abs(a - b) > SIZE_TOLERANCE for a, b in zip(sorted(size), sorted(want_size))):
                    continue
                turned = part.copy()
                turned.rotate(FreeCAD.Vector(0, 0, 0), FreeCAD.Vector(*axis), 90)
            mesh, size, low = measure(turned)
            if fits(size):
                mesh.translate(*(b - a for a, b in zip(low, want_min)))
                mesh.write(str(target))
                print(f"Written: {target}, size {[round(v, 1) for v in size]}"
                      + ("" if axis is None else f", turned 90 degrees around {axis}"))
                return
    sys.exit(f"No model of size {list(want_size)} for {name} in this file. Nothing written. Found: "
             + ", ".join(str([round(v, 1) for v in size]) for size in sizes))


if __name__ == "__main__":
    main()
