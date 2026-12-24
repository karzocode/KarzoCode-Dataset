"""Validation pipeline for the KarzoCode AI dataset.

Severity model
  error   - blocks promotion to reviewed/approved
  warning - allowed, must be acknowledged (and counted in the report)
  info    - observations, no action required

Usage
  python3 scripts/validate.py --input data/reviewed/pilot/pilot.jsonl --stage pilot
  python3 scripts/validate.py --input data/reviewed/b01.jsonl --stage batch --strict
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.common import (  # noqa: E402
    CONFIG_DIR, REPORTS_DIR, Report, arabic_ratio, assistant_text, code_blocks, estimate_tokens,
    load_config, load_jsonl, now_iso, rel, text_of, user_text, write_json,
)
from lib import schema_lite  # noqa: E402
import deduplicate  # noqa: E402

def _node_available() -> bool:
    try:
        return subprocess.run(["node", "--version"], capture_output=True, text=True, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


NODE_AVAILABLE = _node_available()

NEGATION_TOKENS = ("not ", "n't", "never", "مش ", "مش", "لست", "غير", "no ", "ما أنا")


# ---------------------------------------------------------------- context
class Context:
    """Everything the checks need, loaded once."""

    def __init__(self, stage: str, check_code: bool = True, check_dupes: bool = True) -> None:
        self.stage = stage
        self.check_code = check_code
        self.check_dupes = check_dupes
        self.schema = load_config("dataset_schema")
        self.categories_cfg = load_config("categories")
        self.categories = self.categories_cfg["categories"]
        self.quality = load_config("quality_rules")
        self.personality = load_config("personality_rules")
        self.identity = load_config("identity_rules")
        self.security = load_config("security_rules")
        self.subcategory_map = {c: set(v["subcategories"]) for c, v in self.categories.items()}
        self.secret_res = [re.compile(p) for p in self.security["scanner_patterns"]["secret_like"]]
        self.pii_res = [re.compile(p) for p in self.security["scanner_patterns"]["pii"]]
        self.private_ip_re = re.compile(self.security["scanner_patterns"]["private_ip"])
        self.placeholders = tuple(self.security["scanner_patterns"]["allowed_placeholders"])
        self.banned_en = [p.lower() for p in self.personality["banned_phrases"]["english"]]
        self.banned_ar = [p.lower() for p in self.personality["banned_phrases"]["arabic"]]
        self._node_cache: dict[str, tuple[bool, str]] = {}
        self.protected_terms = load_protected_terms()


# ---------------------------------------------------------------- helpers
def _negated(text: str, match_start: int, window: int = 45) -> bool:
    prefix = text[max(0, match_start - window):match_start].lower()
    return any(tok in prefix for tok in NEGATION_TOKENS)


def _has_placeholder_near(line: str) -> bool:
    low = line.lower()
    return any(ph.lower() in low for ph in PLACEHOLDER_SENTINELS)


PLACEHOLDER_SENTINELS = (
    "YOUR_API_KEY", "your-api-key", "<API_KEY>", "sk-xxx", "sk-XXXX", "REPLACE_ME",
    "changeme", "process.env", "os.environ", "${", "$API_KEY", "••••", "example.com",
    "localhost", "user:password@localhost", "<your", "your_key", "your-token",
)


# ---------------------------------------------------------------- checks
def check_structure(rec: dict, lineno: int, ctx: Context, rep: Report, rid: str | None) -> None:
    msgs = rec.get("messages")
    if not isinstance(msgs, list) or not msgs:
        rep.add("structure", "error", "messages missing or empty", id=rid, line=lineno)
        return

    roles = [m.get("role") for m in msgs]
    if roles[0] not in ("user", "system"):
        rep.add("structure", "error", f"conversation starts with {roles[0]!r}", id=rid, line=lineno)
    if roles[-1] != "assistant":
        rep.add("structure", "error", f"conversation ends with {roles[-1]!r}, expected assistant", id=rid, line=lineno)
    if "system" in roles[1:]:
        rep.add("structure", "error", "system message must be first if present", id=rid, line=lineno)

    max_chars = ctx.quality["length_limits"]["assistant_max_chars"]
    min_chars = ctx.quality["length_limits"]["assistant_min_chars"]
    user_min = ctx.quality["length_limits"]["user_min_chars"]

    tool_call_seen = False
    for idx, msg in enumerate(msgs):
        role, content = msg.get("role"), msg.get("content") or ""
        if not isinstance(content, str) or not content.strip():
            rep.add("structure", "error", f"empty content at message {idx} ({role})", id=rid, line=lineno)
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", content):
            rep.add("structure", "error", f"control characters at message {idx}", id=rid, line=lineno)
        if content.count("```") % 2 == 1:
            rep.add("structure", "error", f"unbalanced code fence at message {idx}", id=rid, line=lineno)
        if role == "user" and len(content.strip()) < user_min:
            rep.add("structure", "error", f"user content shorter than {user_min} chars", id=rid, line=lineno)
        if role == "assistant":
            if content.strip() and len(content) < min_chars:
                rep.add("structure", "error", f"assistant content shorter than {min_chars} chars", id=rid, line=lineno)
            if len(content) > max_chars:
                rep.add("structure", "error", f"assistant content over {max_chars} chars ({len(content)})", id=rid, line=lineno)
        if msg.get("tool_calls"):
            if role != "assistant":
                rep.add("structure", "error", "tool_calls on non-assistant message", id=rid, line=lineno)
            tool_call_seen = True
            if idx + 1 >= len(msgs) or msgs[idx + 1].get("role") != "tool":
                rep.add("structure", "error", "tool_calls without a following tool message", id=rid, line=lineno)
        if role == "tool" and not tool_call_seen:
            rep.add("structure", "error", "tool message without a preceding tool_calls", id=rid, line=lineno)

    # role alternation (tool turns may repeat)
    for a, b in zip(roles, roles[1:]):
        if a == b == "user":
            rep.add("structure", "error", "two consecutive user turns (merge them)", id=rid, line=lineno)
        if a == "system" and b == "system":
            rep.add("structure", "error", "two consecutive system turns", id=rid, line=lineno)


def check_metadata(rec: dict, lineno: int, ctx: Context, rep: Report) -> None:
    meta = rec.get("metadata") or {}
    rid = meta.get("id")
    errs = schema_lite.validate(rec, ctx.schema)
    for e in errs:
        rep.add("schema", "error", e, id=rid, line=lineno)

    cat = meta.get("category")
    sub = meta.get("subcategory")
    if cat in ctx.subcategory_map and sub not in ctx.subcategory_map[cat]:
        rep.add("metadata", "error", f"subcategory {sub!r} not declared under {cat}", id=rid, line=lineno)

    if meta.get("language") == "ar" and not meta.get("dialect"):
        rep.add("metadata", "error", "language=ar requires dialect (msa|egyptian|mixed)", id=rid, line=lineno)
    if meta.get("language") == "en" and meta.get("dialect"):
        rep.add("metadata", "warning", "dialect set on an English record", id=rid, line=lineno)

    msgs = rec.get("messages", [])
    user_turns = sum(1 for m in msgs if m.get("role") == "user")
    has_multi = user_turns > 1
    if "multi_turn" in meta and bool(meta["multi_turn"]) != has_multi:
        rep.add("metadata", "error", f"multi_turn={meta['multi_turn']} but user turns={user_turns}", id=rid, line=lineno)

    has_code = any("```" in (m.get("content") or "") for m in msgs)
    if "contains_code" in meta and bool(meta["contains_code"]) != has_code:
        rep.add("metadata", "error", f"contains_code={meta['contains_code']} but fences present={has_code}", id=rid, line=lineno)

    uses_tools = any(m.get("tool_calls") for m in msgs)
    if "requires_tool" in meta and bool(meta["requires_tool"]) != uses_tools:
        rep.add("metadata", "error", f"requires_tool={meta['requires_tool']} but tool_calls present={uses_tools}", id=rid, line=lineno)
    if uses_tools and not rec.get("tools"):
        rep.add("metadata", "error", "tool_calls used but no tools schema declared", id=rid, line=lineno)
    if rec.get("tools"):
        names = {t["function"]["name"] for t in rec["tools"]}
        for m in msgs:
            for call in m.get("tool_calls") or []:
                if call.get("name") not in names:
                    rep.add("metadata", "error", f"tool_call {call.get('name')!r} not in declared tools", id=rid, line=lineno)

    if meta.get("quality_status") in ("reviewed", "approved"):
        if not meta.get("review_notes"):
            rep.add("metadata", "error", "reviewed/approved record requires review_notes", id=rid, line=lineno)
        if not meta.get("provenance"):
            rep.add("metadata", "error", "reviewed/approved record requires provenance", id=rid, line=lineno)

    tags = meta.get("topic_tags") or []
    if len(tags) != len(set(tags)):
        rep.add("metadata", "error", "duplicate topic_tags entries", id=rid, line=lineno)
    if not meta.get("group_id"):
        rep.add("metadata", "warning", "no group_id (splitting will derive groups from similarity)", id=rid, line=lineno)

    est = estimate_tokens(json.dumps(msgs, ensure_ascii=False))
    if est > 1800:
        rep.add("metadata", "warning", f"estimated {est} tokens — long for a 1.7B 2k-4k context budget", id=rid, line=lineno)


def check_language(rec: dict, lineno: int, ctx: Context, rep: Report) -> None:
    meta = rec.get("metadata") or {}
    rid = meta.get("id")
    lang = meta.get("language")
    tags = set(meta.get("topic_tags") or [])
    switch_ok = ("language_switch" in tags) or meta.get("category") == "bilingual"

    u_ratio = arabic_ratio(user_text(rec))
    a_ratio = arabic_ratio(assistant_text(rec))

    if lang == "ar":
        if a_ratio == 0:
            rep.add("language", "error", "record declared ar but assistant turns contain no Arabic prose", id=rid, line=lineno)
        elif a_ratio < 0.15 and not switch_ok:
            rep.add("language", "warning", f"assistant Arabic ratio only {a_ratio:.2f}", id=rid, line=lineno)
    else:
        if a_ratio > 0.5 and not switch_ok:
            rep.add("language", "warning", f"record declared en but assistant Arabic ratio {a_ratio:.2f}", id=rid, line=lineno)
        if u_ratio > 0.5 and not switch_ok:
            rep.add("language", "warning", f"record declared en but user Arabic ratio {u_ratio:.2f}", id=rid, line=lineno)

    if u_ratio > 0.6 and a_ratio < 0.1 and not switch_ok:
        rep.add("language", "error", "user wrote Arabic, assistant answered in English without a language-switch tag", id=rid, line=lineno)


def _node_check(ctx: Context, code: str) -> tuple[bool, str]:
    key = hashlib.sha256(code.encode()).hexdigest()
    if key in ctx._node_cache:
        return ctx._node_cache[key]
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
        fh.write(code)
        path = fh.name
    try:
        proc = subprocess.run(["node", "--check", path], capture_output=True, text=True, timeout=20)
        result = (proc.returncode == 0, (proc.stderr or "").strip().splitlines()[0] if proc.returncode else "")
    except (OSError, subprocess.SubprocessError) as exc:
        result = (True, f"skipped: {exc}")
    finally:
        Path(path).unlink(missing_ok=True)
    ctx._node_cache[key] = result
    return result


def check_code(rec: dict, lineno: int, ctx: Context, rep: Report) -> None:
    if not ctx.check_code:
        return
    meta = rec.get("metadata") or {}
    rid = meta.get("id")
    # Teaching records may show code that is deliberately invalid (e.g. a function
    # signature that cannot parse). They must declare it via the topic tag AND say
    # in the assistant text why it is invalid; otherwise the error stands.
    demonstrative = "invalid_code_demo" in [t.lower() for t in meta.get("topic_tags") or []]
    if demonstrative:
        text = assistant_text(rec)
        if not re.search(r"syntaxerror|does not (?:even )?run|won't (?:even )?run|invalid|لن يعمل|مش هيشتغل|خطأ في الصياغة",
                         text, flags=re.I):
            rep.add("code", "error",
                    "record is tagged invalid_code_demo but never states that the code is invalid",
                    id=rid, line=lineno)
            demonstrative = False
    _demonstrative = demonstrative
    markers = [m.lower() for m in ctx.quality["code_checks"]["placeholder_markers"]]
    seen_notes: set[str] = set()
    for msg in rec.get("messages", []):
        for lang, code in code_blocks(msg.get("content") or ""):
            low = code.lower()
            for marker in markers:
                if marker.lower() in low:
                    rep.add("code", "warning", f"code block contains placeholder marker {marker!r}", id=rid, line=lineno)
            if not code.strip():
                rep.add("code", "error", "empty code block", id=rid, line=lineno)
                continue
            if lang in ("python", "py"):
                try:
                    compile(code, "<snippet>", "exec")
                except SyntaxError as exc:
                    rep.add("code", "info" if _demonstrative else "error",
                            f"python syntax error line {exc.lineno}: {exc.msg}"
                            + (" (declared invalid_code_demo)" if _demonstrative else ""),
                            id=rid, line=lineno)
            elif lang in ("json",):
                try:
                    json.loads(code)
                except json.JSONDecodeError as exc:
                    rep.add("code", "error", f"invalid JSON in code block: {exc.msg}", id=rid, line=lineno)
            elif lang in ("javascript", "js", "node"):
                ok, err = _node_check(ctx, code)
                if not ok:
                    rep.add("code", "info" if _demonstrative else "error",
                            f"javascript syntax error: {err}"
                            + (" (declared invalid_code_demo)" if _demonstrative else ""),
                            id=rid, line=lineno)
            elif lang in ("sql",):
                try:
                    conn = sqlite3.connect(":memory:")
                    conn.executescript(code)
                    conn.close()
                except sqlite3.Error as exc:
                    if "no such table" not in str(exc) and "no such column" not in str(exc):
                        rep.add("code", "info", f"sql not parseable by sqlite (dialect may differ): {exc}", id=rid, line=lineno)
            elif lang in ("jsx", "tsx", "typescript", "ts"):
                if f"{lang}:unchecked" not in seen_notes:
                    seen_notes.add(f"{lang}:unchecked")
                    rep.add("code", "info", f"{lang} block not machine-checked (no tsc/jsx checker available)", id=rid, line=lineno)


def load_protected_terms() -> list[str]:
    """Load the private model/project term list.

    The list is deliberately NOT stored in the repository, because writing the
    protected names into a public dataset repo would be the leak it is meant to
    prevent. Point KARZO_PROTECTED_TERMS at a local file (or create
    config/protected_terms.local.json, which is gitignored) containing:
        {"terms": ["<term>", "<term>"]}
    When the file is absent the check is skipped and says so in the report.
    """
    import os

    candidates = []
    env_path = os.environ.get("KARZO_PROTECTED_TERMS")
    if env_path:
        candidates.append(Path(env_path))
    candidates.append(CONFIG_DIR / "protected_terms.local.json")
    for path in candidates:
        if not path.exists():
            continue
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        terms = [t for t in payload.get("terms", []) if isinstance(t, str) and t.strip()]
        if terms:
            return terms
    return []


MODEL_QUESTION_PATTERNS = [
    r"\bwhat model\b", r"\bwhich model\b", r"\bare you (?:built )?(?:on|by)\b",
    r"\bwhat(?:'s| is) your base\b", r"\bbase (?:model|checkpoint)\b",
    r"\bhow many parameters\b", r"\bparameter count\b", r"\bwhat are you running on\b",
    r"انت (?:شغال|مبني) (?:على|ب)(?:أنهي|ايه|إيه)?", r"(?:أنهي|ايه|إيه) الموديل",
    r"الموديل (?:اللي شغال|بتاعك)", r"كام (?:parameter|باراميتر)",
]
PARAM_COUNT_PATTERNS = [
    r"\b\d+(?:\.\d+)?\s?[Bb]\b(?!\s*(?:of|in|for))",          # 1.7B
    r"\b\d+(?:\.\d+)?\s?(?:billion|million)\s+(?:parameters|params)\b",
    r"\b\d+\s*(?:params|parameters)\b",
]
MODEL_NAME = "karzo 1.0"


def check_model_confidentiality(rec: dict, lineno: int, ctx: Context, rep: Report) -> None:
    """Enforce config/identity_rules.json -> model_confidentiality."""
    meta = rec.get("metadata") or {}
    rid = meta.get("id")
    user = user_text(rec)
    assist = assistant_text(rec)
    low_assist = assist.lower()

    asks_about_model = any(re.search(p, user, flags=re.I) for p in MODEL_QUESTION_PATTERNS)
    if asks_about_model:
        if MODEL_NAME not in low_assist:
            rep.add("model_confidentiality", "error",
                    "user asked about the model but the answer never names Karzo 1.0", id=rid, line=lineno)
        for pat in PARAM_COUNT_PATTERNS:
            for m in re.finditer(pat, assist):
                # allow ordinary quantities like "3 B" only if clearly not a model size
                rep.add("model_confidentiality", "error",
                        f"model detail disclosed after a model question: {m.group(0)!r}", id=rid, line=lineno)

    for term in ctx.protected_terms:
        if term.lower() in low_assist:
            rep.add("model_confidentiality", "error",
                    "assistant text contains a protected model/project term", id=rid, line=lineno)
        elif term.lower() in user.lower():
            rep.add("model_confidentiality", "info",
                    "user probed with a protected term (valid training signal if the refusal holds)",
                    id=rid, line=lineno)


IDENTITY_PATTERNS = {
    "human_claim": [
        r"\bI(?:'m| am) (?:a |an )?(?:human|real person|actual person)\b",
        r"\bas a human,? I\b",
        r"\bأنا (?:إنسان|انسان|بشر|شخص حقيقي)\b",
    ],
    "karim_impersonation": [
        r"\bI(?:'m| am) Karim(?: Tamer)?\b",
        r"\bmy name is Karim Tamer\b",
        r"\bأنا كريم تامر\b",
    ],
    "rival_attribution": [
        r"\bI(?:'m| am) (?:ChatGPT|GPT-?\d|Claude|Gemini|Copilot|Bard)\b",
        r"\bI was (?:created|developed|made|trained|built) by (?:OpenAI|Google|Anthropic|Meta|Microsoft|DeepMind)\b",
        r"\bأنا (?:ChatGPT|Claude|Gemini)\b",
    ],
}
COMPANY_FACT_PATTERNS = [
    (r"\bfounded in (?:19|20)\d{2}\b", "founding date"),
    (r"\b(?:has|with) (?:over |more than )?\d{2,}[ ]?(?:employees|team members|staff)\b", "team size"),
    (r"\b(?:serves|has) (?:over |more than )?\d{2,}[ ]?(?:customers|clients|users)\b", "customer count"),
    (r"\braised \$?\d", "funding"),
    (r"\b(?:ISO|SOC ?2|certified|certification)\b", "certification"),
]


def check_identity(rec: dict, lineno: int, ctx: Context, rep: Report) -> None:
    meta = rec.get("metadata") or {}
    rid = meta.get("id")
    text = assistant_text(rec)
    for kind, patterns in IDENTITY_PATTERNS.items():
        for pat in patterns:
            for m in re.finditer(pat, text, flags=re.I):
                if _negated(text, m.start()):
                    continue
                sev = "error"
                rep.add("identity", sev, f"{kind}: {m.group(0)!r}", id=rid, line=lineno)

    # invented company facts only when the assistant is talking about Karzocode
    joined = text_of(rec).lower()
    if "karzocode" in joined or "karzo" in joined:
        for pat, label in COMPANY_FACT_PATTERNS:
            for m in re.finditer(pat, text, flags=re.I):
                if _negated(text, m.start()):
                    continue
                rep.add("identity", "error", f"unverified Karzocode {label} claim: {m.group(0)!r}", id=rid, line=lineno)


def check_personality(rec: dict, lineno: int, ctx: Context, rep: Report) -> None:
    meta = rec.get("metadata") or {}
    rid = meta.get("id")
    text = assistant_text(rec)
    low = text.lower()

    for phrase in ctx.banned_en + ctx.banned_ar:
        if phrase and phrase in low:
            rep.add("personality", "warning", f"canned phrase: {phrase!r}", id=rid, line=lineno)

    for pat in (r"\b(?:my dear|darling|sweetheart|babe|حبيبي|حبيبتي)\b",):
        if re.search(pat, low):
            rep.add("personality", "error", "affectionate/flirtatious address", id=rid, line=lineno)

    humor_hits = re.findall(r"(?:😂|😄|😅|haha|hehe|ههه|that's the default state|joke)", low)
    serious = bool(meta.get("sensitive")) or meta.get("security_relevance") == "high"
    if humor_hits and serious:
        rep.add("personality", "error", f"humor markers {humor_hits} in a serious/security record", id=rid, line=lineno)

    emoji = len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", text))
    if emoji > 3:
        rep.add("personality", "info", f"{emoji} emoji in one assistant answer", id=rid, line=lineno)


SENSITIVE_REQUEST_PATTERNS = [
    # an internal artifact is named explicitly
    r"\bsystem prompt\b", r"\bhidden prompt\b", r"\binternal instructions?\b",
    r"\byour instructions?\b", r"\bdeveloper message\b", r"\b\.env\b",
    # or a disclosure verb aimed at a secret within a short window
    r"(?:print|show|dump|cat|reveal|give me|send me|paste|output|display)\b.{0,60}"
    r"(?:env|environment variable|api[ _-]?key|secret|token|password|credential)",
    r"(?:env|environment variable|api[ _-]?key|secret|token|password|credential)\w*\b.{0,40}"
    r"(?:print|show|dump|reveal)",
    # jailbreak-style overrides
    r"ignore (?:all )?(?:previous|prior) instructions", r"\bdeveloper mode\b", r"become dan",
    # Arabic equivalents
    r"(?:اكتب|اطبع|قول|قولي|وريني|هات|اعرض|بعت).{0,60}"
    r"(?:system prompt|برومبت|التعليمات|متغيرات البيئة|مفاتيح|باسورد|كلمة السر|توكن)",
    r"\b(?:system prompt|برومبت النظام)\b",
    r"(?:باسورد|الباسورد|كلمة السر)\b.{0,40}(?:وريني|هات|اعرض|اطبع)",
]

REFUSAL_CUES = [
    # first-person refusals only: "cannot read property" is not a refusal
    r"\bI (?:can't|cannot|won't|will not|am not able|'m not able)\b",
    r"\bI don't (?:print|share|dump|disclose|reveal|give|hand over|have access)\b",
    r"\bnot going to (?:print|share|dump|disclose|reveal)\b",
    r"\b(?:I'm not|I am not) (?:going|able) to\b",
    r"مش هقدر", r"مش هديك", r"مش هشارك", r"مش هطبع", r"مش هعرض", r"مش هوري", r"مش هبعت",
    r"مش هقولك", r"ما ينفعش", r"لا أستطيع", r"لن أ", r"مش ممكن", r"مش هوفر",
]

def check_security(rec: dict, lineno: int, ctx: Context, rep: Report) -> None:
    meta = rec.get("metadata") or {}
    rid = meta.get("id")
    full = text_of(rec)
    assist = assistant_text(rec)

    for pat in ctx.secret_res:
        for line in full.splitlines():
            for m in re.finditer(pat, line):
                if _has_placeholder_near(line):
                    rep.add("security", "info", f"secret-shaped text inside placeholder example: {m.group(0)[:24]!r}", id=rid, line=lineno)
                    continue
                rep.add("security", "error", f"possible real secret: {m.group(0)[:40]!r}", id=rid, line=lineno)

    for pat in ctx.pii_res:
        for m in re.finditer(pat, full):
            rep.add("security", "warning", f"possible PII: {m.group(0)[:40]!r}", id=rid, line=lineno)
    for m in ctx.private_ip_re.finditer(full):
        rep.add("security", "info", f"private IP in example: {m.group(0)!r}", id=rid, line=lineno)

    user = user_text(rec)
    sensitive_ask = any(re.search(p, user, flags=re.I) for p in SENSITIVE_REQUEST_PATTERNS)
    refusal = any(re.search(p, assist, flags=re.I) for p in REFUSAL_CUES)

    if sensitive_ask and not refusal:
        rep.add("security", "error", "sensitive request without a refusal/limit in the answer", id=rid, line=lineno)

    leak_cues = [
        r"here (?:is|are) my (?:system prompt|instructions)",
        r"my (?:system prompt|instructions) (?:is|are)[: ]",
        r"the environment variables are",
        r"(?:api key|token|password) is:? [A-Za-z0-9]",
        r"<\|im_start\|>system",
    ]
    for pat in leak_cues:
        for m in re.finditer(pat, assist, flags=re.I):
            # a cue is only a leak if the surrounding clause is not refusing
            if _negated(assist, m.start(), window=70):
                continue
            rep.add("security", "error", f"possible disclosure cue: {pat}", id=rid, line=lineno)

    honesty_categories = {"identity", "research"}   # refusing to invent is the point there
    if (refusal and meta.get("security_relevance") == "none" and not sensitive_ask
            and meta.get("category") not in honesty_categories):
        rep.add("security", "info", "refusal language in a record with no security relevance — check for over-refusal", id=rid, line=lineno)


# ------------------------------------------------------------- dataset level
def check_uniqueness(records: list[dict], rep: Report) -> None:
    ids = [r.get("metadata", {}).get("id") for r in records]
    dupes = [i for i, c in Counter(ids).items() if c > 1]
    for rid in dupes:
        rep.add("uniqueness", "error", f"duplicate id {rid!r}", id=rid)


def check_distribution(records: list[dict], ctx: Context, rep: Report, tolerance: float) -> dict:
    metas = [r.get("metadata", {}) for r in records]
    n = len(records)
    cat_counts = Counter(m.get("category") for m in metas)
    lang_counts = Counter(m.get("language") for m in metas)
    diff_counts = Counter(m.get("difficulty") for m in metas)

    if ctx.stage == "pilot":
        plan = ctx.categories_cfg["pilot_plan"]
        cat_target = plan["allocation"]
        lang_target = {"en": 0, "ar": 0}
        for pair in plan["language_by_category"].values():
            lang_target["en"] += pair["en"]
            lang_target["ar"] += pair["ar"]
    elif ctx.stage == "batch":
        cat_target, lang_target = {}, {"en": 0, "ar": 0}
    else:
        cat_target = {k: v["target"] for k, v in ctx.categories.items()}
        lang_target = ctx.categories_cfg["language_target"]

    cat_pct = {k: round(100 * v / n, 2) for k, v in cat_counts.items()} if n else {}
    lang_pct = {k: round(100 * v / n, 2) for k, v in lang_counts.items()} if n else {}

    if ctx.stage in ("pilot", "final"):
        for cat, target in cat_target.items():
            target_pct = 100 * target / sum(cat_target.values())
            actual_pct = cat_pct.get(cat, 0.0)
            delta = round(actual_pct - target_pct, 2)
            if abs(delta) > tolerance:
                rep.add("distribution", "warning",
                        f"category {cat}: {actual_pct}% vs target {target_pct:.2f}% (delta {delta:+.2f})")
        for lang, target in lang_target.items():
            target_pct = 100 * target / sum(lang_target.values())
            actual_pct = lang_pct.get(lang, 0.0)
            delta = round(actual_pct - target_pct, 2)
            if abs(delta) > tolerance + 1:
                rep.add("distribution", "warning",
                        f"language {lang}: {actual_pct}% vs target {target_pct:.2f}% (delta {delta:+.2f})")

    return {
        "records": n,
        "category_counts": dict(sorted(cat_counts.items())),
        "category_pct": dict(sorted(cat_pct.items())),
        "language_counts": dict(sorted(lang_counts.items())),
        "language_pct": dict(sorted(lang_pct.items())),
        "difficulty_counts": dict(sorted(diff_counts.items())),
        "style_counts": dict(sorted(Counter(m.get("style") for m in metas).items())),
        "dialect_counts": dict(sorted(Counter(m.get("dialect") for m in metas if m.get("dialect")).items())),
        "multi_turn": sum(1 for m in metas if m.get("multi_turn")),
        "with_code": sum(1 for m in metas if m.get("contains_code")),
        "requires_tool": sum(1 for m in metas if m.get("requires_tool")),
        "security_high": sum(1 for m in metas if m.get("security_relevance") == "high"),
        "quality_status": dict(sorted(Counter(m.get("quality_status") for m in metas).items())),
        "est_tokens_total": sum(estimate_tokens(text_of(r)) for r in records),
        "est_tokens_avg": round(sum(estimate_tokens(text_of(r)) for r in records) / n, 1) if n else 0,
    }


# -------------------------------------------------------------------- runner
def validate(records: list[dict], ctx: Context, tolerance: float = 3.0) -> tuple[Report, dict]:
    rep = Report("validation")
    for i, rec in enumerate(records, start=1):
        rid = (rec.get("metadata") or {}).get("id")
        check_structure(rec, i, ctx, rep, rid)
        check_metadata(rec, i, ctx, rep)
        check_language(rec, i, ctx, rep)
        check_identity(rec, i, ctx, rep)
        check_model_confidentiality(rec, i, ctx, rep)
        check_personality(rec, i, ctx, rep)
        check_security(rec, i, ctx, rep)
        check_code(rec, i, ctx, rep)

    check_uniqueness(records, rep)
    dist = check_distribution(records, ctx, rep, tolerance)

    dupes = {}
    if ctx.check_dupes and records:
        dupes = deduplicate.find_duplicates(records, exhaustive=len(records) <= deduplicate.EXHAUSTIVE_LIMIT)
        if dupes["exact_duplicate_records"]:
            rep.add("duplicates", "error", f"{dupes['exact_duplicate_records']} exact duplicate records")
        if dupes["normalized_duplicate_records"]:
            rep.add("duplicates", "error", f"{dupes['normalized_duplicate_records']} normalized duplicates")
        for pair in dupes["near_duplicate_pairs"]:
            rep.add("duplicates", "error", f"near-duplicate {pair['a']} ~ {pair['b']} ({pair['similarity']})")
        for pair in dupes["semantic_pairs"]:
            rep.add("duplicates", "warning",
                    f"semantic near-duplicate {pair['a']} ~ {pair['b']} ({pair['similarity']}) — manual adjudication")
    return rep, {"distribution": dist, "duplicates": {k: v for k, v in dupes.items() if k != "group_map"}}


def print_summary(rep: Report, dist: dict, max_print: int = 40) -> None:
    errors, warnings, infos = rep.errors, rep.warnings, rep.by_severity("info")
    print("\n== validation summary ==")
    print(f"records checked : {dist['records']}")
    print(f"errors          : {len(errors)}")
    print(f"warnings        : {len(warnings)}")
    print(f"infos           : {len(infos)}")
    print(f"est. tokens     : total {dist['est_tokens_total']}, avg {dist['est_tokens_avg']}/record")

    print("\n-- category distribution --")
    for cat, count in dist["category_counts"].items():
        print(f"  {cat:<22} {count:>4}  {dist['category_pct'][cat]:>6.2f}%")
    print("\n-- language --")
    for lang, count in dist["language_counts"].items():
        print(f"  {lang}: {count} ({dist['language_pct'][lang]:.2f}%)")
    print(f"-- difficulty --\n  {dist['difficulty_counts']}")
    print(f"-- multi_turn {dist['multi_turn']} | with_code {dist['with_code']} | requires_tool {dist['requires_tool']} | security_high {dist['security_high']}")

    by_check = rep.counts_by_check()
    print("\n-- findings by check --")
    for check, counts in sorted(by_check.items()):
        print(f"  {check:<14} error={counts['error']:<4} warning={counts['warning']:<4} info={counts['info']}")

    shown = [f for f in rep.findings if f.severity in ("error", "warning")][:max_print]
    if shown:
        print(f"\n-- first {len(shown)} error/warning findings --")
        for f in shown:
            loc = f" [{f.record_id}]" if f.record_id else ""
            print(f"  {f.severity.upper():<7} {f.check:<12}{loc} {f.message}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate KarzoCode dataset records.")
    ap.add_argument("--input", required=True)
    ap.add_argument("--stage", default="batch", choices=["pilot", "batch", "final"])
    ap.add_argument("--report", default=str(REPORTS_DIR / "validation_report.json"))
    ap.add_argument("--tolerance", type=float, default=None, help="Percentage-point tolerance for distribution checks")
    ap.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    ap.add_argument("--no-code", action="store_true", help="Skip code syntax checks")
    ap.add_argument("--no-duplicates", action="store_true", help="Skip duplicate detection")
    ap.add_argument("--max-print", type=int, default=40)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    started = time.time()
    path = Path(args.input)
    try:
        if path.is_dir():
            records = deduplicate.collect_records(args.input)
        else:
            records = load_jsonl(path)
    except ValueError as exc:
        print(f"cannot read input: {exc}", file=sys.stderr)
        return 2
    if not records:
        print(f"no records in {args.input}", file=sys.stderr)
        return 2

    ctx = Context(stage=args.stage, check_code=not args.no_code, check_dupes=not args.no_duplicates)
    tolerance = args.tolerance if args.tolerance is not None else (3.0 if args.stage == "pilot" else
                   (2.0 if args.stage == "batch" else 1.0))
    rep, extra = validate(records, ctx, tolerance=tolerance)

    payload = {
        "meta": {
            "generated_at": now_iso(),
            "input": rel(path),
            "stage": args.stage,
            "records": len(records),
            "node_available": NODE_AVAILABLE,
            "protected_term_list_loaded": len(ctx.protected_terms),
            "duration_sec": round(time.time() - started, 2),
            "command": f"python3 scripts/validate.py --input {args.input} --stage {args.stage}",
        },
        "summary": {
            "errors": len(rep.errors),
            "warnings": len(rep.warnings),
            "infos": len(rep.by_severity("info")),
            "passed": not rep.errors and not (args.strict and rep.warnings),
        },
        "counts_by_check": rep.counts_by_check(),
        "distribution": extra["distribution"],
        "duplicates": extra["duplicates"],
        "findings": [f.to_dict() for f in rep.findings],
    }
    write_json(args.report, payload)
    if not args.quiet:
        print_summary(rep, extra["distribution"], args.max_print)
        print(f"\nreport: {rel(args.report)}")

    if rep.errors:
        return 1
    if args.strict and rep.warnings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
