import collections
import pathlib
import sys

from emailforensics.auth_results import parse_authentication_results
from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1])
any_ext = len(sys.argv) > 2 and sys.argv[2] == "all"
ids, results, warns, count = (collections.Counter() for _ in range(4))
n = 0

for p in root.rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.name == "cmds" or p.stat().st_size > 5_000_000:
        continue
    if not any_ext and p.suffix.lower() != ".eml":
        continue
    n += 1
    ars = parse_file(p).get_all("Authentication-Results")
    count[len(ars)] += 1
    for raw in ars:
        r = parse_authentication_results(raw)
        ids[r.authserv_id or "<none>"] += 1
        for w in r.warnings:
            warns[w] += 1
        for x in r.results:
            results[f"{x.method}={x.result}"] += 1

print("files:", n)
print("Authentication-Results headers per file:", dict(sorted(count.items())))
print("authserv-ids:", ids.most_common(8))
print("parse warnings:", dict(warns))
for k, v in results.most_common(30):
    print(f"{v:6d}  {k}")