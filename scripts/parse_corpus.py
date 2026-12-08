import collections
import pathlib
import sys
import time

from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1])
any_ext = len(sys.argv) > 2 and sys.argv[2] == "all"
n = crashed = 0
kinds = collections.Counter()
crashes = []
t0 = time.time()

for p in root.rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.name == "cmds" or p.stat().st_size > 5_000_000:
        continue
    if not any_ext and p.suffix.lower() != ".eml":
        continue
    n += 1
    try:
        e = parse_file(p)
    except Exception as exc:
        crashed += 1
        crashes.append((str(p), type(exc).__name__))
        continue
    for w in e.warnings:
        kinds[w] += 1
    if n % 2000 == 0:
        print("...", n)

print(f"parsed: {n}  crashed: {crashed}  time: {time.time() - t0:.1f}s")
for w, c in kinds.most_common(15):
    print(f"{c:6d}  {w}")
for path, kind in crashes[:10]:
    print("CRASH", kind, path)