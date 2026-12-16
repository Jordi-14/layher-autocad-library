"""Check the block library's static consistency without AutoCAD."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = (root / "LayherSnap.lsp").read_text()
specs = re.findall(r'^\s*\("([^"]+)"\s+"([^"]+)"\s+"([BVHDPTRE])"\s', src, re.M)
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
