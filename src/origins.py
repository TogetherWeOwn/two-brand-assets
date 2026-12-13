"""Verify extracted originals byte for byte and hash them for future use."""

from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from art import parts
from shapely import affinity
import sys

files = sorted(Path("originals").iterdir())
assert len(files) == 24
lines = []
with ZipFile(sys.argv[1]) as z:
    for f in files:
        data = f.read_bytes()
        assert z.read(f.suffix[1:].upper() + "/" + f.name) == data
        lines.append(sha256(data).hexdigest() + "  " + str(f))
Path("proof/originals.sha256").write_text("\n".join(lines) + "\n")
for icon, logo in zip(parts("Icon"), parts()):
    diff = (
        affinity.translate(icon, xoff=131.03).symmetric_difference(logo).area
        / logo.area
    )
    print("relative area difference between original artboards", diff)
    assert affinity.translate(icon, xoff=131.03).hausdorff_distance(logo) < 0.01
print("24 byte matches and five paths within 0.01 artboard unit")
