import pathlib
import sys

from emailforensics.parser import parse_file

ROOT = pathlib.Path(r"data\raw\phishing_pot\email")

for num in sys.argv[1:]:
    e = parse_file(ROOT / f"sample-{num}.eml")
    print("==", num)
    for k in ("From", "Return-Path", "Reply-To", "Sender", "To",
              "Authentication-Results", "Received-SPF"):
        print(f"  {k}:", (e.get(k) or "-")[:220])