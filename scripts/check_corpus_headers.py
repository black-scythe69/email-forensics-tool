import collections
import pathlib
import sys
from email import policy
from email.parser import BytesParser

root = pathlib.Path(sys.argv[1])
any_ext = len(sys.argv) > 2 and sys.argv[2] == "all"
fields = ("Authentication-Results", "DKIM-Signature", "Received-SPF", "Message-ID", "Date")
have = collections.Counter()
hops = collections.Counter()
n = errors = 0

for p in root.rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.name == "cmds" or p.stat().st_size > 5_000_000:
        continue
    if not any_ext and p.suffix.lower() != ".eml":
        continue
    try:
        msg = BytesParser(policy=policy.default).parsebytes(p.read_bytes(), headersonly=True)
    except Exception:
        errors += 1
        continue
    n += 1
    if n % 2000 == 0:
        print("...", n, "files")
    hops[min(len(msg.get_all("Received", [])), 6)] += 1
    for f in fields:
        if msg.get(f):
            have[f] += 1

print(f"files parsed: {n}  errors: {errors}")
print("Received-hop counts (6 means 6+):", dict(sorted(hops.items())))
for f in fields:
    print(f"{f}: {have[f]} ({100 * have[f] // max(n, 1)}%)")    