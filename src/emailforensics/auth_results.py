from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class AuthResult:
    method: str
    result: str
    reason: str | None = None
    comment: str = ""
    props: dict[str, str] = field(default_factory=dict)


@dataclass
class AuthResults:
    authserv_id: str | None
    results: list[AuthResult]
    raw: str
    warnings: list[str] = field(default_factory=list)

    def first(self, method: str) -> AuthResult | None:
        for r in self.results:
            if r.method == method:
                return r
        return None


_MARK = re.compile(r"\x00(\d+)\x00")
_KV = re.compile(r'([A-Za-z0-9_.\-]+)=("[^"]*"|\S*)')


def _strip_comments(s: str) -> tuple[str, list[str], bool]:
    """Replace each (possibly nested) comment with a marker; return the comments."""
    out: list[str] = []
    comments: list[str] = []
    cur: list[str] = []
    depth = 0
    for ch in s:
        if ch == "(":
            depth += 1
            if depth > 1:
                cur.append(ch)
        elif ch == ")" and depth > 0:
            depth -= 1
            if depth == 0:
                comments.append("".join(cur))
                cur = []
                out.append(f" \x00{len(comments) - 1}\x00 ")
            else:
                cur.append(ch)
        elif depth > 0:
            cur.append(ch)
        else:
            out.append(ch)
    balanced = depth == 0
    if not balanced:
        comments.append("".join(cur))
        out.append(f" \x00{len(comments) - 1}\x00 ")
    return "".join(out), comments, balanced


def parse_authentication_results(raw: str) -> AuthResults:
    res = AuthResults(authserv_id=None, results=[], raw=raw)
    text = " ".join(raw.split())
    clean, comments, balanced = _strip_comments(text)
    if not balanced:
        res.warnings.append("unbalanced comment")

    segments = [s.strip() for s in clean.split(";") if s.strip()]
    for i, seg in enumerate(segments):
        plain = _MARK.sub(" ", seg).strip()
        if i == 0 and "=" not in plain:
            res.authserv_id = plain.split()[0] if plain.split() else None
            continue
        if plain.lower() == "none":
            continue
        pairs = _KV.findall(plain)
        if not pairs:
            res.warnings.append("unparsed segment")
            continue
        method, result = pairs[0]
        if not re.fullmatch(r"[A-Za-z]+", result.strip('"')):
            res.warnings.append("unparsed segment")
            continue
        reason = None
        props: dict[str, str] = {}
        for k, v in pairs[1:]:
            v = v.strip('"')
            if k.lower() == "reason":
                reason = v
            else:
                props[k.lower()] = v
        seg_comments = " ".join(comments[int(n)] for n in _MARK.findall(seg))
        res.results.append(
            AuthResult(
                method=method.lower(),
                result=result.strip('"').lower(),
                reason=reason,
                comment=seg_comments,
                props=props,
            )
        )
    return res