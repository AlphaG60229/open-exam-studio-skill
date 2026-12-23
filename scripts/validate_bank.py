#!/usr/bin/env python3
"""Validate an Open Exam Studio JSON bank or single-file HTML bundle.

Standard library only. Checks structure, answers and source fields. It does
NOT go online: whether a quote matches the official text needs a human.
"""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

PROFILES = Path(__file__).resolve().parent.parent / "profiles"
STATUSES = ("verified", "upload", "needs_review")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2300-\u23FF\u200d\ufe0f]")
BANK_RE = re.compile(r'<script id="BANK_DATA" type="application/json">(.*?)</script>', re.S)
EXT_LOAD_RES = (
    re.compile(r'<(?:script|img|iframe|link|source|video|audio)\b[^>]*(?:src|href)\s*=\s*["\']?(?:https?:)?//[^\s>]+', re.I),
    re.compile(r'url\(\s*["\']?(?:https?:)?//[^)]+', re.I),
    re.compile(r'@import\b[^;]+', re.I),
    re.compile(r'\b(?:fetch|importScripts|sendBeacon)\s*\(|\bnew\s+(?:XMLHttpRequest|WebSocket|EventSource)\b'),
)


def is_text(x):
    return isinstance(x, str) and bool(x.strip())


def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def date_error(x):
    try:
        d = date.fromisoformat(x)
    except (TypeError, ValueError):
        return "must be YYYY-MM-DD"
    # One day of slack: the author may be ahead of this machine's time zone.
    return "is in the future" if d > date.today() + timedelta(days=1) else None


def load_profile(profile_id):
    for p in sorted(PROFILES.glob("*.json")):
        data = json.loads(p.read_text("utf-8"))
        if data.get("profile_id") == profile_id:
            return data
    return None


def check_answer(q):
    t, ans, opts = q.get("type"), q.get("answer"), q.get("options")
    if t in ("single", "multi"):
        if not isinstance(opts, list) or len(opts) < 2 or not all(map(is_text, opts)):
            return ["needs at least 2 text options"]
        errs = ["duplicate options"] if len({o.strip() for o in opts}) != len(opts) else []
        picks = [ans] if t == "single" else ans
        if not isinstance(picks, list) or not picks or not all(is_int(x) and 0 <= x < len(opts) for x in picks):
            errs.append(f"invalid {t} answer")
        elif len(set(picks)) != len(picks):
            errs.append("duplicate answer indices")
        return errs
    if t == "tf":
        return [] if isinstance(ans, bool) else ["tf answer must be boolean"]
    if t == "fill":
        errs = [] if is_num(ans) else ["fill answer must be a number"]
        if "tolerance" in q and not (is_num(q["tolerance"]) and q["tolerance"] >= 0):
            errs.append("tolerance must be >= 0")
        return errs
    if t == "essay":
        errs = [] if is_text(q.get("model_answer")) else ["essay requires model_answer"]
        rubric = q.get("rubric")
        if not isinstance(rubric, list) or not rubric:
            return errs + ["essay requires rubric"]
        for i, r in enumerate(rubric):
            ok = (isinstance(r, dict) and is_text(r.get("criterion")) and is_num(r.get("points")) and r["points"] >= 0
                  and isinstance(r.get("keywords"), list) and all(map(is_text, r["keywords"])))
            if not ok:
                errs.append(f"rubric[{i}] is malformed")
        return errs
    return [f"unsupported type {t!r}"]


def check_source(src, mode, domains):
    if not isinstance(src, dict):
        return ["source missing"]
    errs = [f"source.{k} missing" for k in ("label", "quote", "checked_date") if not is_text(src.get(k))]
    status = src.get("status")
    if status not in STATUSES:
        errs.append(f"source.status must be one of {', '.join(STATUSES)}")
    if is_text(src.get("checked_date")) and date_error(src["checked_date"]):
        errs.append(f"source.checked_date {date_error(src['checked_date'])}")
    if status in ("verified", "upload") and not is_text(src.get("ref")):
        errs.append("source.ref missing")
    if mode == "upload_only" and status == "verified":
        errs.append("upload_only banks must use status 'upload'")
    if status == "verified":
        url = urlsplit(src["url"]) if is_text(src.get("url")) else None
        if url is None or url.scheme != "https" or not url.hostname:
            errs.append("verified source needs an https url")
        elif domains is not None and url.hostname not in domains:
            errs.append(f"{url.hostname} is not in the profile's allowed_domains")
    return errs


def validate_bank(bank):
    """Return (errors, warnings)."""
    if not isinstance(bank, dict):
        return ["bank must be a JSON object"], []
    errors, warnings = [], []
    if bank.get("schema_version") != "1.0.0":
        errors.append("schema_version must be '1.0.0'")
    meta = bank.get("meta") if isinstance(bank.get("meta"), dict) else {}
    for k in ("id", "title", "source_mode", "profile_id", "updated_at"):
        if not is_text(meta.get(k)):
            errors.append(f"meta.{k} is required")
    mode = meta.get("source_mode")
    if mode not in ("upload_only", "allowlist"):
        errors.append("meta.source_mode must be upload_only or allowlist")
    if is_text(meta.get("updated_at")) and date_error(meta["updated_at"]):
        errors.append(f"meta.updated_at {date_error(meta['updated_at'])}")
    domains = None
    if mode == "allowlist" and is_text(meta.get("profile_id")):
        profile = load_profile(meta["profile_id"])
        if profile is None:
            warnings.append(f"profile '{meta['profile_id']}' not found; source domains were not checked")
        else:
            domains = set(profile.get("allowed_domains", []))
    questions = bank.get("questions")
    if not isinstance(questions, list) or not questions:
        return errors + ["questions must be a non-empty list"], warnings
    seen = set()
    for i, q in enumerate(questions):
        if not isinstance(q, dict):
            errors.append(f"questions[{i}] must be an object")
            continue
        qid = q.get("id") if is_text(q.get("id")) else f"questions[{i}]"
        found = [f"{k} missing" for k in ("id", "topic", "stem", "explanation") if not is_text(q.get(k))]
        if qid in seen:
            found.append("duplicate question id")
        seen.add(qid)
        found += check_answer(q) + check_source(q.get("source"), mode, domains)
        errors += [f"{qid}: {m}" for m in found]
        if isinstance(q.get("source"), dict) and q["source"].get("status") == "needs_review":
            warnings.append(f"{qid}: source still needs review")
    return errors, warnings


def validate_html(text):
    """Return (errors, warnings, bank) for a single-file bundle."""
    m = BANK_RE.search(text)
    if not m:
        return ["#BANK_DATA script tag not found"], [], None
    errors, warnings = [], []
    engine = text[:m.start(1)] + text[m.end(1):]
    csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]*)"', engine)
    policy = csp.group(1) if csp else ""
    for rule in ("default-src 'none'", "connect-src 'none'"):
        if rule not in policy:
            errors.append(f"CSP must contain {rule}")
    for rx in EXT_LOAD_RES:
        errors += [f"external load or network call: {x[:80]}" for x in rx.findall(engine)]
    if "<" in m.group(1):
        errors.append("#BANK_DATA contains a raw '<'; write it as \\u003c")
    if EMOJI_RE.search(text):
        warnings.append("emoji or symbol characters found")
    try:
        return errors, warnings, json.loads(m.group(1))
    except json.JSONDecodeError as e:
        return errors + [f"#BANK_DATA is not valid JSON: {e}"], warnings, None


def main(argv):
    if len(argv) != 2:
        print("Usage: python3 validate_bank.py <bank.json | index.html>")
        return 2
    path = Path(argv[1])
    errors, warnings = [], []
    try:
        text = path.read_text("utf-8")
        if path.suffix.lower() in (".html", ".htm"):
            errors, warnings, bank = validate_html(text)
        else:
            bank = json.loads(text)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        print(f"[FAIL] {path.name}: {e}")
        return 1
    if bank is not None:
        e, w = validate_bank(bank)
        errors += e
        warnings += w
    for w in warnings:
        print("[WARN]", w)
    if errors:
        print(f"[FAIL] {path.name}")
        for e in errors:
            print("  -", e)
        return 1
    print(f"[OK] {path.name}: {len(bank['questions'])} questions. Quotes were not compared with the official text.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
