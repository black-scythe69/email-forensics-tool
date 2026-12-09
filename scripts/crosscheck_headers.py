import pathlib
import re
import sys

from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1])
any_ext = len(sys.argv) > 2 and sys.argv[2] == "all"
HDR = re.compile(rb"^[!-9;-~]+:", re.M)  # header-name characters, no spaces, then a colon
n = bad = 0

for p in root.rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.name == "cmds" or p.stat().st_size > 5_000_000:
        continue
    if not any_ext and p.suffix.lower() != ".eml":
        continue
    data = p.read_bytes()
    head = re.split(rb"\r?\n[ \t]*\r?\n", data, maxsplit=1)[0]
    expected = len(HDR.findall(head))
    got = len(parse_file(p).headers)
    n += 1
    if expected != got:
        bad += 1
        if bad <= 15:
            print(f"{p.name}: raw-count={expected} parser={got}")

print(f"checked: {n}  mismatches: {bad}")