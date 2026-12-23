import collections
import email
import pathlib
import sys
from email import policy

from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1])
raw_c: collections.Counter = collections.Counter()
parser_c: collections.Counter = collections.Counter()
differ: list[str] = []

for p in root.rglob("*.eml"):
    msg = email.message_from_bytes(p.read_bytes(), policy=policy.default)
    raw = collections.Counter(type(d).__name__ for d in msg.defects)
    got = collections.Counter(
        w.split(": ", 1)[1] for w in parse_file(p).warnings if w.startswith("defect: ")
    )
    raw_c.update(raw)
    parser_c.update(got)
    if raw != got and len(differ) < 5:
        differ.append(p.name)

print("stdlib message-level defects:", dict(raw_c))
print("parser 'defect:' warnings   :", dict(parser_c))
print("first files where they differ:", differ)