import collections
import pathlib
import re
import sys

from emailforensics.parser import parse_file

root = pathlib.Path(sys.argv[1])
want = sys.argv[2] if len(sys.argv) > 2 else None
HTML_EXT = (".html", ".htm", ".shtml")
URLISH = re.compile(
    r"hxxp\S*|www\.\S+|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|net|org|info|xyz|top|ru|in)\b\S*",
    re.I,
)
members = collections.defaultdict(list)

for p in root.rglob("*.eml"):
    e = parse_file(p)
    if e.urls:
        continue
    text = e.body_text + " " + e.body_html
    if any(a.content_type == "text/html" or (a.filename or "").lower().endswith(HTML_EXT)
           for a in e.attachments):
        kind = "html attachment"
    elif URLISH.search(text):
        kind = "url-like text without scheme"
    elif e.attachments:
        kind = "other attachment only"
    elif not text.strip():
        kind = "empty body"
    else:
        kind = "text only, no url-like string"
    members[kind].append((p, e, text))

if want is None:
    for kind, items in sorted(members.items(), key=lambda kv: -len(kv[1])):
        print(len(items), kind, [p.name for p, _, _ in items[:4]])
else:
    if want == "other attachment only":
        c = collections.Counter(a.content_type for _, e, _ in members[want] for a in e.attachments)
        print(c.most_common(8))
    for p, e, text in members[want][:8]:
        print("==", p.name)
        if want == "url-like text without scheme":
            print("  matches:", [m.group(0)[:60] for m in URLISH.finditer(text)][:6])
        elif want == "other attachment only":
            print("  attachments:", [(a.content_type, a.filename) for a in e.attachments][:4])
        else:
            print("  body:", " ".join(text.split())[:200])