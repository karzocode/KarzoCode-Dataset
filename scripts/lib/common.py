"""Shared helpers for the KarzoCode dataset pipeline.

Standard library only: the pipeline must run on the project laptop
(Ubuntu, Python 3.10+, no third-party packages) and on Colab.
"""
from __future__ import annotations

import json
import math
import os
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = REPO_ROOT / "config"
DATA_DIR = REPO_ROOT / "data"
REPORTS_DIR = REPO_ROOT / "reports"

SEVERITIES = ("error", "warning", "info")


# --------------------------------------------------------------------------- io
def load_config(name: str) -> dict:
    """Load config/<name>.json (name may be given with or without .json)."""
    if not name.endswith(".json"):
        name += ".json"
    path = CONFIG_DIR / name
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def read_jsonl(path: str | Path) -> Iterator[tuple[int, dict | None, str | None]]:
    """Yield (line_number, parsed_record_or_None, error_message_or_None)."""
    path = Path(path)
    with path.open(encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            line = line.rstrip("\n")
            if not line.strip():
                yield lineno, None, "blank line (JSONL must not contain empty lines)"
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                yield lineno, None, f"invalid JSON: {exc.msg} at column {exc.colno}"
                continue
            if not isinstance(obj, dict):
                yield lineno, None, "record is not a JSON object"
                continue
            yield lineno, obj, None


def load_jsonl(path: str | Path) -> list[dict]:
    """Load all records, raising on the first malformed line."""
    records = []
    for lineno, obj, err in read_jsonl(path):
        if err:
            raise ValueError(f"{path}:{lineno}: {err}")
        records.append(obj)
    return records


def write_jsonl(path: str | Path, records: Iterable[dict]) -> int:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False, sort_keys=False) + "\n")
            count += 1
    return count


def write_json(path: str | Path, payload: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def rel(path: str | Path) -> str:
    """Path relative to repo root when possible (for stable reports)."""
    path = Path(path).resolve()
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


# ------------------------------------------------------------------- findings
@dataclass
class Finding:
    check: str
    severity: str
    message: str
    record_id: str | None = None
    line: int | None = None
    field: str | None = None

    def to_dict(self) -> dict:
        out = {"check": self.check, "severity": self.severity, "message": self.message}
        if self.record_id:
            out["id"] = self.record_id
        if self.line is not None:
            out["line"] = self.line
        if self.field:
            out["field"] = self.field
        return out


@dataclass
class Report:
    name: str
    findings: list[Finding] = field(default_factory=list)

    def add(self, check: str, severity: str, message: str, **kw) -> None:
        assert severity in SEVERITIES, severity
        if "id" in kw:  # callers pass the record id; the field is called record_id
            kw["record_id"] = kw.pop("id")
        self.findings.append(Finding(check=check, severity=severity, message=message, **kw))

    def extend(self, findings: Iterable[Finding]) -> None:
        self.findings.extend(findings)

    def by_severity(self, severity: str) -> list[Finding]:
        return [f for f in self.findings if f.severity == severity]

    @property
    def errors(self) -> list[Finding]:
        return self.by_severity("error")

    @property
    def warnings(self) -> list[Finding]:
        return self.by_severity("warning")

    def counts_by_check(self) -> dict:
        out: dict[str, dict[str, int]] = {}
        for f in self.findings:
            bucket = out.setdefault(f.check, {"error": 0, "warning": 0, "info": 0})
            bucket[f.severity] += 1
        return out


# --------------------------------------------------------------------- text
ARABIC_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")
LATIN_RE = re.compile(r"[A-Za-z]")
CODE_FENCE_RE = re.compile(r"```([A-Za-z0-9_+-]*)\n(.*?)```", re.S)
CODE_FENCE_OPEN_RE = re.compile(r"^\s*```", re.M)

TASHKEEL = "\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED"
TATWEEL = "\u0640"


def strip_code_fences(text: str) -> str:
    """Return text with fenced code blocks removed (prose only)."""
    return CODE_FENCE_RE.sub(" ", text)


def arabic_ratio(text: str, strip_code: bool = True) -> float:
    """Fraction of Arabic letters among all letters present."""
    if strip_code:
        text = strip_code_fences(text)
    ar = len(ARABIC_RE.findall(text))
    la = len(LATIN_RE.findall(text))
    total = ar + la
    if total == 0:
        return 0.0
    return ar / total


def normalize_text(text: str) -> str:
    """Normalization used for duplicate detection (see config/quality_rules.json)."""
    text = strip_code_fences(text) if "```" in text else text
    text = text.lower()
    # Arabic normalization: diacritics, tatweel, alef/ya variants
    text = re.sub(f"[{TASHKEEL}]", "", text)
    text = text.replace(TATWEEL, "")
    text = re.sub("[إأآٱ]", "ا", text)
    text = text.replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي").replace("ة", "ه")
    text = unicodedata.normalize("NFKC", text)
    # drop punctuation / symbols but keep letters, digits, spaces
    text = "".join(
        ch if (ch.isalnum() or ch.isspace()) else " " for ch in text
    )
    text = re.sub(r"\s+", " ", text).strip()
    return text


def code_blocks(content: str) -> list[tuple[str, str]]:
    """Extract fenced code blocks as (lang, code)."""
    return [(m.group(1).strip().lower(), m.group(2)) for m in CODE_FENCE_RE.finditer(content)]


def estimate_tokens(text: str) -> int:
    """Rough tokenizer-independent estimate.

    English ~4 chars/token; Arabic is denser in characters per token for
    BPE vocabularies, ~2.5 chars/token. Explicitly an estimate, used only for
    length budgeting, never reported as a measured token count.
    """
    ar = len(ARABIC_RE.findall(text))
    la = len(LATIN_RE.findall(text)) + len(re.findall(r"[\d\s]", text))
    return int(math.ceil(ar / 2.5 + la / 4.0))


def text_of(conv: dict, role: str | None = None) -> str:
    parts = []
    for msg in conv.get("messages", []):
        if role and msg.get("role") != role:
            continue
        content = msg.get("content") or ""
        parts.append(content)
    return "\n".join(parts)


def conversation_text(conv: dict) -> str:
    """All message contents concatenated (used for dedup / scanning)."""
    return text_of(conv)


def user_text(conv: dict) -> str:
    return text_of(conv, "user")


def assistant_text(conv: dict) -> str:
    return text_of(conv, "assistant")


def category_index() -> dict:
    """category -> full config block."""
    return load_config("categories")["categories"]


def batch_code(batch: str) -> str:
    return "pilot" if batch in ("pilot", "p01") else batch


def guess_language(text: str) -> str:
    return "ar" if arabic_ratio(text) >= 0.35 else "en"
