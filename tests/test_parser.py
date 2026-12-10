import hashlib

from emailforensics.parser import parse_bytes

SIMPLE = b"""Received: from a.example (a.example [192.0.2.1]) by b.example; Mon, 1 Jan 2026 00:00:00 +0000
Received: from c.example by a.example; Mon, 1 Jan 2026 00:00:01 +0000
From: one@example.com
From: two@example.com
Subject: hi

Visit http://example.com/a, or https://example.org/b.
"""


def test_order_and_duplicates_preserved():
    e = parse_bytes(SIMPLE)
    assert [h.name for h in e.headers][:4] == ["Received", "Received", "From", "From"]
    assert e.get_all("From") == ["one@example.com", "two@example.com"]
    assert len(e.get_all("received")) == 2


def test_raw_hash_matches_input():
    assert parse_bytes(SIMPLE).raw_sha256 == hashlib.sha256(SIMPLE).hexdigest()


def test_urls_deduped_and_trailing_punctuation_stripped():
    e = parse_bytes(SIMPLE + b"http://example.com/a\n")
    assert e.urls == ["http://example.com/a", "https://example.org/b"]


HTML = b"""Content-Type: multipart/alternative; boundary="B"

--B
Content-Type: text/plain

plain part
--B
Content-Type: text/html

<a href="http://evil.example/login">click</a>
--B--
"""


def test_html_links_extracted():
    e = parse_bytes(HTML)
    assert "http://evil.example/login" in e.urls
    assert e.body_text.strip() == "plain part"


ATTACH = b"""Content-Type: multipart/mixed; boundary="B"

--B
Content-Type: text/plain

body
--B
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="a.bin"
Content-Transfer-Encoding: base64

aGVsbG8=
--B--
"""


def test_attachment_hash_and_size():
    e = parse_bytes(ATTACH)
    assert len(e.attachments) == 1
    a = e.attachments[0]
    assert a.filename == "a.bin" and a.size == 5
    assert a.sha256 == hashlib.sha256(b"hello").hexdigest()


NESTED = b"""Content-Type: multipart/mixed; boundary="B"

--B
Content-Type: text/plain

outer body
--B
Content-Type: message/rfc822

From: inner@example.com
Content-Type: text/plain

SECRET inner body
--B--
"""


def test_attached_email_does_not_leak_into_body():
    e = parse_bytes(NESTED)
    assert "SECRET" not in e.body_text
    assert any(a.content_type == "message/rfc822" for a in e.attachments)


def test_unknown_charset_does_not_crash():
    raw = b'Content-Type: text/plain; charset="x-no-such-charset"\n\ncaf\xc3\xa9\n'
    e = parse_bytes(raw)
    assert "caf" in e.body_text
    assert any("unknown charset" in w for w in e.warnings)


def test_garbage_does_not_crash():
    for blob in (b"", b"\x00\xff\xfe" * 50, b"not an email at all"):
        parse_bytes(blob)
        
BROKEN_MULTIPART = b"""Content-Type: multipart/mixed; boundary="NOPE"

hello http://x.example/y
"""


def test_multipart_without_parts_still_yields_body_and_urls():
    e = parse_bytes(BROKEN_MULTIPART)
    assert "http://x.example/y" in e.urls
    assert not any(a.content_type.startswith("multipart/") for a in e.attachments)
    assert any("multipart without parsed parts" in w for w in e.warnings)
    
MALFORMED_CT = b'Content-Type: text/html charset=windows-1252\n\n<a href="http://x.example/z">z</a>\n'


def test_malformed_content_type_missing_semicolon():
    e = parse_bytes(MALFORMED_CT)
    assert "http://x.example/z" in e.urls
    assert not e.attachments
    assert any("malformed Content-Type" in w for w in e.warnings)
    
WS_LINE = b"Subject: x\nList-Unsubscribe: <a@example.com>\n \nX-After: yes\n\nbody\n"


def test_whitespace_only_line_in_headers_warns_and_headers_continue():
    e = parse_bytes(WS_LINE)
    assert e.get("X-After") == "yes"
    assert any("whitespace-only line inside header block" in w for w in e.warnings)
    
SPACE_COLON = b"From : a@example.com\nSubject: x\n\nbody\n"
MBOX_LINE = b"From someone@example.com Mon Jan  1 00:00:00 2026\nSubject: x\n\nbody\n"


def test_from_with_space_before_colon_is_recovered():
    e = parse_bytes(SPACE_COLON)
    assert e.get("From") == "a@example.com"
    assert any("space before colon" in w for w in e.warnings)


def test_real_mbox_line_is_not_turned_into_from_header():
    e = parse_bytes(MBOX_LINE)
    assert e.get("From") is None
    assert any("mbox From_ line" in w for w in e.warnings)