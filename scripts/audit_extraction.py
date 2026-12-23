import collections
import pathlib
import sys

from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1])
any_ext = len(sys.argv) > 2 and sys.argv[2] == "all"
counts = collections.Counter()
examples = collections.defaultdict(list)


def flag(kind, path):
    counts[kind] += 1
    if len(examples[kind]) < 20:
        examples[kind].append(str(path))


n = 0
for p in root.rglob("*"):
    if not p.is_file() or ".git" in p.parts or p.name == "cmds" or p.stat().st_size > 5_000_000:
        continue
    if not any_ext and p.suffix.lower() != ".eml":
        continue
    n += 1
    e = parse_file(p)
    if not e.headers:
        flag("no headers parsed", p)
    if not e.body_text.strip() and not e.body_html.strip():
        flag("empty body", p)
    if any(a.content_type.startswith("multipart/") for a in e.attachments):
        flag("multipart treated as attachment", p)
    if not e.urls:
        flag("no urls", p)
    if len(e.get_all("From")) > 1:
        flag("multiple From headers", p)
    froms = e.get_all("From")
    if not froms:
        flag("From header absent", p)
    elif not any(f.strip() for f in froms):
        flag("From header empty", p)

print("files:", n)
for kind, c in counts.most_common():
    print(f"{c:6d}  {kind}")
    for ex in examples[kind]:
        print("          ", ex)