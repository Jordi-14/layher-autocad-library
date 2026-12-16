"""Check the block library's static consistency without AutoCAD."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = (root / "LayherSnap.lsp").read_text()
spec_pattern = r'^\s*\("([^"]+)"\s+"([^"]+)"\s+"([BVHDPTRE])"\s'
specs = re.findall(spec_pattern, src.split('; BEGIN LEGACY SPECS')[0], re.M)
legacy = re.findall(spec_pattern, src.split('; BEGIN LEGACY SPECS')[1].split('; END LEGACY SPECS')[0], re.M)
assert legacy and not ({r[0] for r in legacy} & {r[0] for r in specs}), 'Legacy names must not overlap new selectable catalog'
assert specs, "No specifications found"
codes = {code for code, _, _ in specs}
names = {name for _, name, _ in specs}
assert len(codes) == len(names) == len(specs), "Duplicate code or block name"
assert {f.stem for f in (root / "Blocs").glob("*.lyb")} == names, "Missing or extra geometry file"

def check_delimiters(content):
    depth = 0
    for line in content.splitlines():
        quoted = escaped = False
        for char in line:
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == ";":
                break
            elif char == '"':
                quoted = True
            elif char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                assert depth >= 0, "Unbalanced Lisp expression"
        assert not quoted, "Unterminated string"
    assert depth == 0, "Unbalanced Lisp expression"

check_delimiters(src)
for name in sorted(names):
    content = (root / "Blocs" / (name + ".lyb")).read_text()
    check_delimiters(content)
    lines = content.splitlines()
    header = re.fullmatch(r'\("([^"]+)"\s+(\d+)\)', lines[0])
    assert header and header[1] == name and int(header[2]) == len(lines) - 1 > 0, name
    for line in lines[1:]:
        assert re.search(r'\(0\s*\.\s*"(LINE|3DFACE)"\)', line), name
        assert re.search(r'\(8\s*\.\s*"0"\)', line), name
        assert re.search(r'\(10\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\)', line), name
        assert re.search(r'\(11\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\)', line), name
assert "/Users/" not in src, "Personal path"
print(f"OK: {len(specs)} blocks, geometry headers/counts, identifiers, Lisp delimiters")

# Compare every nominal block definition with the named DXF catalog, including
# vertex coordinates and instances, not just filenames.
from collections import Counter

def dxf_records(file):
    lines=file.read_text(encoding="ascii").splitlines()
    assert len(lines)%2==0, file
    record=[]
    for group,val in zip(lines[::2],lines[1::2]):
        group=int(group)
        if group==0 and record:
            yield record
            record=[]
        record.append((group,val))
    if record:
        yield record

def face_from_dxf(record):
    values=dict(record)
    assert values[0]=="3DFACE"
    return tuple(tuple(round(float(values[i+j*10]),6) for j in range(3)) for i in range(10,14))

catalog=root/"CAD"/"LayherSnap-Nominal-Catalog.dxf"
block_faces={}
active=None
inserts=[]
for record in dxf_records(catalog):
    values=dict(record)
    if values.get(0)=="BLOCK":
        active=values[2]
        assert active not in block_faces
        block_faces[active]=[]
    elif values.get(0)=="ENDBLK":
        assert active
        active=None
    elif values.get(0)=="3DFACE" and active:
        block_faces[active].append(face_from_dxf(record))
    elif values.get(0)=="INSERT":
        inserts.append(values[2])
nominal={n for c,n,k in specs if c.startswith("MOD-")}
assert set(block_faces)==nominal==set(inserts)
assert all(n==1 for n in Counter(inserts).values())
for name,faces in block_faces.items():
    expected=[]
    for line in (root/"Blocs"/(name+".lyb")).read_text().splitlines()[1:]:
        assert '(0 . "3DFACE")' in line
        vertices=re.findall(r'\((1[0-3])\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\)',line)
        assert len(vertices)==4, name
        expected.append(tuple(tuple(round(float(v),6) for v in x[1:]) for x in vertices))
    assert faces==expected, f"DXF and LYB differ: {name}"
    assert all(len(set(f))>=3 for f in faces), f"Degenerate face: {name}"
import csv
with (root/"CAD"/"catalog.csv").open(newline="",encoding="utf-8") as f:
    rows=list(csv.DictReader(f))
assert {(r["Code"],r["Block"]) for r in rows}=={(c,n) for c,n,k in specs if c.startswith("MOD-")}
assert len(rows)==len(nominal)
sample=root/"CAD"/"LayherSnap-Connection-Demo.dxf"
sample_defs=set()
sample_inserts=[]
for record in dxf_records(sample):
    values=dict(record)
    if values.get(0)=="BLOCK": sample_defs.add(values[2])
    if values.get(0)=="INSERT": sample_inserts.append(values[2])
assert set(sample_inserts)==sample_defs<=nominal
print(f"OK: {len(nominal)} nominal DXF blocks, {sum(map(len,block_faces.values()))} matching mesh faces, catalog rows and {len(sample_inserts)} demo inserts")
