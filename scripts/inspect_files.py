import email
import pathlib
import re
import sys

from emailforensics.parser import parse_file

ROOT = pathlib.Path(r"data\raw\phishing_pot\email")

for arg in sys.argv[1:]:
    p = pathlib.Path(arg)
    if not p.exists():
        p = ROOT / f"sample-{arg}.eml"
    raw = p.read_bytes()
    e = parse_file(p)
    head = re.split(rb"\r?\n\r?\n", raw, maxsplit=1)[0]
    print("==", p.name, "| bytes:", len(raw), "| headers:", len(e.headers))
    print("  first header names:", [h.name for h in e.headers[:6]])
    print("  Content-Type:", (e.get("Content-Type") or "-")[:80])
    print("  attachments:", [(a.content_type, a.size) for a in e.attachments][:4])
    print("  warnings:", e.warnings[:4])
    print("  first bytes:", repr(raw[:100]))
    print("  bytes after header block:", len(raw) - len(head))
    print("  From-like lines:", [l[:70] for l in re.findall(rb"(?im)^from[ \t]*:[^\r\n]*", head)][:3])
    print("  From raw values:", [h.raw[:70] for h in e.headers if h.name.lower() == "from"])
    print("  unixfrom:", repr(email.message_from_bytes(raw).get_unixfrom()))