import argparse
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from getpass import getpass


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="smtp.zoho.in")
    p.add_argument("--port", type=int, default=587)
    p.add_argument("--user", required=True)
    p.add_argument("--to", required=True)
    p.add_argument("--tag", required=True, help="e.g. GT-smtp-01")
    a = p.parse_args()

    msg = EmailMessage()
    msg["From"] = a.user
    msg["To"] = a.to
    msg["Subject"] = f"{a.tag} test mail"
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=a.user.split("@")[1])
    msg.set_content("this mail is only for testing")

    password = getpass("SMTP password (app password if 2FA is on): ")
    ctx = ssl.create_default_context()
    with smtplib.SMTP(a.host, a.port, timeout=30) as s:
        s.starttls(context=ctx)
        s.login(a.user, password)
        s.send_message(msg)
    print("sent", a.tag)


if __name__ == "__main__":
    main()