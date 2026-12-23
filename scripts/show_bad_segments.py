import pathlib
import re
import sys

from emailforensics.auth_results import _KV, _MARK, _strip_comments
from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else r"data\raw\phishing_pot\email")
shown = 0
for p in sorted(root.rglob("*.eml")):
    e = parse_file(p)
    for raw in e.get_all("Authentication-Results"):
        clean, _, _ = _strip_comments(" ".join(raw.split()))
        segs = [s.strip() for s in clean.split(";") if s.strip()]
        for i, seg in enumerate(segs):
            plain = _MARK.sub(" ", seg).strip()
            if i == 0 and "=" not in plain:
                continue
            pairs = _KV.findall(plain)
            if not pairs or not re.fullmatch(r"[A-Za-z]+", pairs[0][1].strip('"')):
                if shown < 12:
                    shown += 1
                    print(p.name, "| segment", i, "of", len(segs), "|", repr(plain[:120]))