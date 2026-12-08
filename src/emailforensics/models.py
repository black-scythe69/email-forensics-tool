from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Header:
    index: int          # position in the original message, 0 = first
    name: str
    raw: str            # as found, folding preserved

    @property
    def value(self) -> str:
        return " ".join(self.raw.split())


@dataclass(frozen=True)
class Attachment:
    filename: str | None
    content_type: str
    size: int
    sha256: str


@dataclass
class ParsedEmail:
    source: str | None
    raw_sha256: str
    headers: list[Header]
    body_text: str = ""
    body_html: str = ""
    urls: list[str] = field(default_factory=list)
    attachments: list[Attachment] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def get_all(self, name: str) -> list[str]:
        n = name.lower()
        return [h.value for h in self.headers if h.name.lower() == n]

    def get(self, name: str, default: str | None = None) -> str | None:
        vals = self.get_all(name)
        return vals[0] if vals else default