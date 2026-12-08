import sys
from email import policy
from email.parser import BytesParser

with open(sys.argv[1], "rb") as f:
    msg = BytesParser(policy=policy.default).parse(f)

print("From:", msg["From"])
print("Return-Path:", msg["Return-Path"])
print()
for i, h in enumerate(msg.get_all("Received", [])):
    print(i, " ".join(str(h).split())[:220])
print()
print("Auth-Results:", " ".join(str(msg.get("Authentication-Results", "none")).split())[:300])
print()
for h in ["Date", "Message-ID", "X-Mailer", "User-Agent", "X-Originating-IP",
          "X-Sender-IP", "Received-SPF", "X-MS-Exchange-Organization-SCL"]:
    print(h + ":", " ".join(str(msg.get(h, "-")).split())[:160])