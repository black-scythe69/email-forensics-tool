from __future__ import annotations

import email
import hashlib
import pathlib
import re
from email import policy
from html.parser import HTMLParser

from .models import Attachment, Header, ParsedEmail

MAX_DEPTH = 20
URL_RE = re.compile(r"""https?://[^\s<>"'\)\]]+""", re.IGNORECASE)
TRAILING = ".,;:!?"


class _LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []

    def handle_starttag(self, tag, attrs):
        for key, val in attrs:
            if key in ("href", "src", "action") and val:
                self.links.append(val.strip())


def _decode(part, warnings: list[str]) -> str:
    payload = part.get_payload(decode=True)
    if payload is None:
        return ""
    charset = part.get_content_charset() or "utf-8"
    try:
        return payload.decode(charset, errors="replace")
    except LookupError:
        warnings.append(f"unknown charset: {charset}")
        return payload.decode("utf-8", errors="replace")


def _ctype(part, warnings: list[str]) -> str:
    """Content type with malformed trailing junk removed, e.g. 'text/html charset=x'."""
    raw = part.get_content_type()
    words = raw.split(";")[0].split()
    clean = words[0] if words else "text/plain"
    if clean != raw:
        warnings.append("malformed Content-Type")
    return clean


def _leaves(part, warnings: list[str], depth: int = 0):
    if depth > MAX_DEPTH:
        warnings.append("MIME nesting too deep; truncated")
        return
    if part.get_content_type() == "message/rfc822":
        yield part
        return
    if part.is_multipart():
        for sub in part.iter_parts():
            yield from _leaves(sub, warnings, depth + 1)
    else:
        yield part


def _extract_urls(text: str, html: str) -> list[str]:
    found: list[str] = [m.group(0).rstrip(TRAILING) for m in URL_RE.finditer(text)]
    if html:
        lp = _LinkParser()
        try:
            lp.feed(html)
        except Exception:
            pass
        found += [u for u in lp.links if u.lower().startswith(("http://", "https://"))]
        found += [m.group(0).rstrip(TRAILING) for m in URL_RE.finditer(html)]
    seen: dict[str, None] = {}
    for u in found:
        seen.setdefault(u, None)
    return list(seen)


def parse_bytes(data: bytes, source: str | None = None) -> ParsedEmail:
    result = ParsedEmail(source=source, raw_sha256=hashlib.sha256(data).hexdigest(), headers=[])
    try:
        msg = email.message_from_bytes(data, policy=policy.default)
    except Exception as exc:
        result.warnings.append(f"fatal parse error: {type(exc).__name__}")
        return result

    pairs = [(name, str(raw)) for name, raw in msg.raw_items()]
    unixfrom = msg.get_unixfrom()
    if unixfrom:
        m = re.match(r"From[ \t]*:[ \t]*(.*)", unixfrom)
        if m:
            pairs.insert(0, ("From", m.group(1)))
            result.warnings.append("From header with space before colon parsed as mbox line; recovered")
        else:
            result.warnings.append("mbox From_ line present")
    for i, (name, raw) in enumerate(pairs):
        result.headers.append(Header(index=i, name=name, raw=raw))

    for d in msg.defects:
        result.warnings.append(f"defect: {type(d).__name__}")
    
    head = re.split(rb"\r?\n\r?\n", data, maxsplit=1)[0]
    if re.search(rb"\n[ \t]+\r?(?=\n)", head):
        result.warnings.append("whitespace-only line inside header block")

    texts: list[str] = []
    htmls: list[str] = []
    for part in _leaves(msg, result.warnings):
        try:
            ctype = _ctype(part, result.warnings)
            filename = part.get_filename()
            disp = part.get_content_disposition() or ""
            for d in part.defects:
                result.warnings.append(f"part defect: {type(d).__name__}")

            # A multipart container that reaches this loop has no parsed parts
            # (broken or missing boundary). Keep its raw payload as text so the
            # body and URLs are not silently lost.
            if ctype.startswith("multipart/"):
                result.warnings.append("multipart without parsed parts; recovered raw payload as text")
                texts.append(_decode(part, result.warnings))
                continue

            if ctype in ("text/plain", "text/html") and disp != "attachment" and not filename:
                (texts if ctype == "text/plain" else htmls).append(_decode(part, result.warnings))
                continue

            if ctype == "message/rfc822":
                inner = part.get_payload()
                payload = inner[0].as_bytes() if inner else b""
            else:
                payload = part.get_payload(decode=True) or b""
            result.attachments.append(
                Attachment(
                    filename=filename,
                    content_type=ctype,
                    size=len(payload),
                    sha256=hashlib.sha256(payload).hexdigest(),
                )
            )
        except Exception as exc:
            result.warnings.append(f"part error: {type(exc).__name__}")

    result.body_text = "\n".join(texts)
    result.body_html = "\n".join(htmls)
    result.urls = _extract_urls(result.body_text, result.body_html)
    return result


def parse_file(path: str | pathlib.Path) -> ParsedEmail:
    p = pathlib.Path(path)
    return parse_bytes(p.read_bytes(), source=str(p))

MALFORMED_CT = b'Content-Type: text/html charset=windows-1252\n\n<a href="http://x.example/z">z</a>\n'


def test_malformed_content_type_missing_semicolon():
    e = parse_bytes(MALFORMED_CT)
    assert "http://x.example/z" in e.urls
    assert not e.attachments
    assert any("malformed Content-Type" in w for w in e.warnings)