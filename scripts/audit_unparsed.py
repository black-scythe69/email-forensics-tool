import collections
import pathlib
import re
import sys

from emailforensics.auth_results import _KV, _MARK, _strip_comments
from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else r"data\raw\phishing_pot\email")
kinds = collections.Counter()
other = []

for p in sorted(root.rglob("*.eml")):
    for raw in parse_file(p).get_all("Authentication-Results"):
        clean, _, _ = _strip_comments(" ".join(raw.split()))
        segs = [s.strip() for s in clean.split(";") if s.strip()]
        for i, seg in enumerate(segs):
            plain = _MARK.sub(" ", seg).strip()
            if i == 0 and "=" not in plain:
                continue
            pairs = _KV.findall(plain)
            if pairs and re.fullmatch(r"[A-Za-z]+", pairs[0][1].strip('"')):
                continue
            if "=?" in plain or plain.endswith("?="):
                kinds["encoded-word fragment"] += 1
            else:
                kinds["other"] += 1
                if len(other) < 10:
                    other.append((p.name, repr(plain[:110])))

print(dict(kinds))
for name, text in other:
    print(name, text)