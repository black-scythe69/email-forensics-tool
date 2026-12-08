import pathlib, sys
from email import policy
from email.parser import BytesParser

for p in pathlib.Path(sys.argv[1]).rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.stat().st_size > 5_000_000:
        continue
    msg = BytesParser(policy=policy.default).parsebytes(p.read_bytes(), headersonly=True)
    if len(msg.get_all("Received", [])) <= 1:
        print(p)