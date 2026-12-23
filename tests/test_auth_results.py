from emailforensics.auth_results import parse_authentication_results as parse

GMAIL = (
    "mx.google.com; dkim=pass header.i=@example.com header.s=sel header.b=abc; "
    "arc=pass (i=1); "
    "spf=pass (google.com: domain of a@example.com designates 192.0.2.10 as permitted sender) "
    "smtp.mailfrom=a@example.com; "
    "dmarc=pass (p=NONE sp=QUARANTINE dis=NONE) header.from=example.com"
)

MS_WITH_ID = (
    "mx.microsoft.com 1; spf=pass (sender IP is 192.0.2.10) smtp.mailfrom=example.com; "
    "dkim=pass (signature was verified) header.d=example.com;"
    "dmarc=pass action=none header.from=example.com;compauth=pass reason=100"
)

EXCHANGE_NO_ID = (
    "spf=none (sender IP is 192.0.2.20) smtp.mailfrom=bad.example; "
    "dkim=none (message not signed) header.d=none;dmarc=none action=none header.from=;"
)

ARC_STRAY = (
    "mx.google.com; dkim=pass header.i=@example.com; "
    "arc=pass (i=1 spf=pass dkdomain=example.com dmarc=pass fromdomain=example.com>); "
    "spf=pass smtp.mailfrom=x@example.com"
)


def test_gmail_style():
    r = parse(GMAIL)
    assert r.authserv_id == "mx.google.com"
    assert r.first("dkim").props["header.i"] == "@example.com"
    assert r.first("spf").result == "pass"
    assert r.first("spf").props["smtp.mailfrom"] == "a@example.com"
    assert "192.0.2.10" in r.first("spf").comment
    assert r.first("dmarc").props["header.from"] == "example.com"


def test_microsoft_style_with_version_and_reason():
    r = parse(MS_WITH_ID)
    assert r.authserv_id == "mx.microsoft.com"
    assert r.first("compauth").result == "pass"
    assert r.first("compauth").reason == "100"
    assert r.first("dkim").props["header.d"] == "example.com"


def test_exchange_without_authserv_id_and_empty_header_from():
    r = parse(EXCHANGE_NO_ID)
    assert r.authserv_id is None
    assert r.first("spf").result == "none"
    assert r.first("dkim").props["header.d"] == "none"
    assert r.first("dmarc").props["header.from"] == ""


def test_stray_character_inside_comment_does_not_create_results():
    r = parse(ARC_STRAY)
    assert [x.method for x in r.results] == ["dkim", "arc", "spf"]


def test_unbalanced_comment_and_garbage_do_not_crash():
    r = parse("mx.example; spf=pass (unclosed comment smtp.mailfrom=a@b")
    assert any("unbalanced" in w for w in r.warnings)
    for blob in ("", ";;;", "none", "mx.example; none", "=== ((("):
        parse(blob)
        
        
def test_encoded_word_tail_is_not_a_result():
    r = parse("mx.example; spf=pass smtp.mailfrom=a@example.com; yng==?= ; dkim=none")
    assert [x.method for x in r.results] == ["spf", "dkim"]
    assert any("unparsed" in w for w in r.warnings)