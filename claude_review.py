"""claude_review.py -- send CAMARF text (never data) to Claude for (1) an adversarial review of a registered finding or
(2) a summary of a structured run log. Ross 2026-12-18: "use it to review findings and summarize run logs".

    python claude_review.py review C-006 --include logs/latest/latest_run_a6_rerun_20261213.log \
        research/strategy_search.py:300-370 [--send]
    python claude_review.py summarize logs/latest/latest_run_data.log [--send]

Without --send nothing leaves the machine: the command prints what would be sent (files, line ranges, sha256, size,
rough cost) so it can be checked first. With --send the result is written to docs/reviews/claude_api/ (.md + .json,
with the exact sources' sha256, model, usage and request id).

What it is and is not (maker != checker): the model reads only the text sent. It cannot run code or open data, so a
review is a TEXT-LEVEL check (internal consistency, overreach, missing caveats, numbers that disagree between the
registry, the draft and the logs). It does not replace re-deriving a claim from real outputs, and its findings are
treated like any reviewer's: re-derived before adoption.

Licensed data never leaves: only allow-listed text files inside the repo are read (docs/, logs/, research/, debug/,
scripts/, top-level .md/.py); output/ and data caches, parquet/csv/pickle and anything outside the repo are refused;
a file that looks like a data dump (many date-indexed numeric rows) is refused, not trimmed, and so is a file over the
size cap unless a line range is given. Nothing is silently truncated.

Auth: the SDK's default credential chain (ANTHROPIC_API_KEY, or an `ant auth login` profile). API calls are billed.
Check: debug/_verify_claude_review.py
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MODEL = "claude-opus-5-5"
PRICE_IN, PRICE_OUT = 4.00, 20.00          # $ per 1M tokens, claude-opus-5-5 (claude-api skill table, 2026-11-03)
MAX_FILE_BYTES = 300_000                   # whole-file cap; larger files need path:a-b
DUMP_ROW_LIMIT = 20                        # >= this many date-indexed numeric rows -> treated as a data dump
OUT_DIR = os.path.join("docs", "reviews", "claude_api")
ALLOWED_DIRS = {"docs", "logs", "research", "debug", "scripts"}
ALLOWED_EXT = {".md", ".py", ".log", ".txt", ".sh", ".err", ".json", ".yaml", ".yml", ".toml"}
DENIED_PARTS = {"output", "data", "cache", "caches", ".git", "wrds", "vault"}
_DATE = re.compile(r"\b(19|20)\d{2}-\d{2}-\d{2}\b")
_FLOAT = re.compile(r"(?<![\w.])-?\d+\.\d+(?:[eE][-+]?\d+)?(?![\w.])")


class GuardError(Exception):
    """A source was refused (licensed-data guard, allow-list, size) or the model's answer is unusable."""


# --------------------------------------------------------------------------------------------- sources and guard
def _resolve(spec: str, root: str):
    m = re.fullmatch(r"(.+?):(\d+)-(\d+)", spec)
    path, rng = (m.group(1), (int(m.group(2)), int(m.group(3)))) if m else (spec, None)
    full = os.path.realpath(os.path.join(root, path))
    rootr = os.path.realpath(root)
    if os.path.commonpath([full, rootr]) != rootr:
        raise GuardError(f"{spec}: outside the repository")
    rel = os.path.relpath(full, rootr).replace("\\", "/")
    parts = rel.split("/")
    ext = os.path.splitext(rel)[1].lower()
    if ext not in ALLOWED_EXT:
        raise GuardError(f"{rel}: file type {ext or '(none)'} not allowed (text only; never parquet/csv/pickle)")
    if any(p.lower() in DENIED_PARTS for p in parts[:-1]):
        raise GuardError(f"{rel}: under a data/output folder -- not sent")
    if len(parts) > 1 and parts[0] not in ALLOWED_DIRS:
        raise GuardError(f"{rel}: folder {parts[0]}/ not on the allow-list {sorted(ALLOWED_DIRS)}")
    if len(parts) == 1 and ext not in {".md", ".py"}:
        raise GuardError(f"{rel}: top-level files must be .md or .py")
    return full, rel, rng


_LOG_STAMP = re.compile(r"^\s*(19|20)\d{2}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?")


def _dump_rows(text: str) -> int:
    """Lines with a date AND >= 3 decimals. A leading log timestamp is not a data date (2026-12-18: per-pair statistic
    lines in timestamped logs were flagged); a date after it still counts."""
    n = 0
    for ln in text.splitlines():
        body = _LOG_STAMP.sub("", ln, count=1)
        if _DATE.search(body) and len(_FLOAT.findall(body)) >= 3:
            n += 1
    return n


def load_source(spec: str, root: str = ROOT) -> str:
    full, rel, rng = _resolve(spec, root)
    if not os.path.isfile(full):
        raise GuardError(f"{rel}: not found")
    with open(full, encoding="utf-8", errors="replace") as f:
        text = f.read()
    if rng:
        lines = text.splitlines()
        a, b = rng
        if not (1 <= a <= b <= len(lines)):
            raise GuardError(f"{spec}: range outside 1-{len(lines)}")
        text = "\n".join(lines[a - 1:b])
    elif len(text.encode("utf-8")) > MAX_FILE_BYTES:
        raise GuardError(f"{rel}: {len(text.encode('utf-8')):,} bytes > {MAX_FILE_BYTES:,}; pass a line range "
                         f"({rel}:a-b) -- nothing is truncated silently")
    n = _dump_rows(text)
    if n >= DUMP_ROW_LIMIT:
        raise GuardError(f"{spec}: {n} date-indexed numeric rows -- looks like a data dump (licensed rows must not "
                         f"leave the machine); pass a line range that excludes them")
    return text


def registry_section(registry: str, claim_id: str) -> str:
    m = re.search(rf"^## {re.escape(claim_id)}\b.*?(?=^## C-\d|\Z)", registry, flags=re.M | re.S)
    if not m:
        raise GuardError(f"{claim_id}: no '## {claim_id}' section in the claims registry")
    return m.group(0).rstrip() + "\n"


def draft_paragraphs(draft: str, claim_id: str) -> list:
    pat = re.compile(rf"\[{re.escape(claim_id)}(?!\d)")
    return [p.strip() for p in re.split(r"\n\s*\n", draft) if pat.search(p)]


# --------------------------------------------------------------------------------------------- requests
REVIEW_SYSTEM = """You are an adversarial reviewer for a quantitative-finance research project (statistical-arbitrage \
pair discovery and a pre-registered trading test). Your job is to try to BREAK the claim you are given, not to confirm it.

You cannot run code and you cannot read data: you see only the text below (a claims-registry entry, the paper-draft \
paragraphs that cite it, and log or code excerpts). Review at the text level: numbers that disagree between sources, \
wording that claims more than the evidence shown, missing caveats (lookahead, in-sample selection, survivorship, \
multiple testing, small samples), arithmetic you can check from the text, and code excerpts that do not do what the \
text says. When a check would need the data, list it under checks_needing_data instead of guessing. Quote the exact \
text you rely on. Report contested points with both sides. Do not invent numbers."""

SUMMARY_SYSTEM = """You summarize one structured run log from a quantitative research pipeline for its author. You see \
only the log text. Report: whether the run completed, failed or stopped early; the key numbers it reports (quote them \
with their line); anything anomalous (warnings, guards that fired, counts that look wrong, steps that took far longer \
than others, zero or empty outputs); and concrete next steps. Do not invent numbers or causes: when the log does not \
say why something happened, say that."""

REVIEW_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["overall_verdict", "summary", "findings", "checks_needing_data", "suggested_wording"],
    "properties": {
        "overall_verdict": {"type": "string", "enum": ["HOLDS", "QUALIFY", "BREAKS"]},
        "summary": {"type": "string"},
        "findings": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["item", "verdict", "issue", "quoted_evidence"],
            "properties": {"item": {"type": "string"},
                           "verdict": {"type": "string", "enum": ["HOLDS", "QUALIFY", "BREAKS"]},
                           "issue": {"type": "string"}, "quoted_evidence": {"type": "string"}}}},
        "checks_needing_data": {"type": "array", "items": {"type": "string"}},
        "suggested_wording": {"type": "array", "items": {"type": "string"}},
    },
}

SUMMARY_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["status", "summary", "key_numbers", "anomalies", "next_steps"],
    "properties": {
        "status": {"type": "string", "enum": ["completed", "completed_with_warnings", "failed", "stopped", "unclear"]},
        "summary": {"type": "string"},
        "key_numbers": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["name", "value", "line"],
            "properties": {"name": {"type": "string"}, "value": {"type": "string"}, "line": {"type": "string"}}}},
        "anomalies": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["what", "line", "why_it_matters"],
            "properties": {"what": {"type": "string"}, "line": {"type": "string"},
                           "why_it_matters": {"type": "string"}}}},
        "next_steps": {"type": "array", "items": {"type": "string"}},
    },
}


def _base_request(system: str, user: str, schema: dict, effort: str) -> dict:
    return {
        "model": MODEL,
        "max_tokens": 64000,
        "thinking": {"type": "adaptive"},
        "output_config": {"effort": effort, "format": {"type": "json_schema", "schema": schema}},
        "betas": ["server-side-fallback-2026-07-01"],
        "fallbacks": "default",            # on a policy refusal the API re-runs the request on a fallback model
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }


def _sources_block(sources: dict) -> str:
    return "\n\n".join(f'<source path="{k}">\n{v}\n</source>' for k, v in sources.items())


def build_review_request(claim_id: str, registry_text: str, draft_paras: list, sources: dict) -> dict:
    user = (f"Claim under review: {claim_id}\n\n<registry_entry>\n{registry_text}</registry_entry>\n\n"
            + "".join(f"<draft_paragraph>\n{p}\n</draft_paragraph>\n" for p in draft_paras)
            + ("\n" + _sources_block(sources) if sources else "")
            + "\n\nTry to break this claim. Give a verdict per item and overall.")
    return _base_request(REVIEW_SYSTEM, user, REVIEW_SCHEMA, effort="high")


def build_summary_request(log_name: str, log_text: str) -> dict:
    user = f"{_sources_block({log_name: log_text})}\n\nSummarize this run log."
    return _base_request(SUMMARY_SYSTEM, user, SUMMARY_SCHEMA, effort="medium")


# --------------------------------------------------------------------------------------------- run
def _estimate(req: dict) -> dict:
    chars = len(req["system"]) + sum(len(m["content"]) for m in req["messages"])
    tin = chars // 4                                    # rough: ~4 characters per token
    return {"input_tokens_est": tin, "input_cost_est_usd": round(tin * PRICE_IN / 1e6, 4),
            "note": f"output (incl. thinking) billed at ${PRICE_OUT:.0f}/1M on top; estimate is rough"}


def run(req: dict, client=None, send: bool = False) -> dict:
    if not send:
        return {"sent": False, **_estimate(req)}
    if client is None:
        import anthropic
        client = anthropic.Anthropic()
    with client.beta.messages.stream(**req) as stream:
        msg = stream.get_final_message()
    if msg.stop_reason == "refusal":
        det = getattr(msg, "stop_details", None)
        raise GuardError(f"model refused (category {getattr(det, 'category', None)}): no result")
    if msg.stop_reason == "max_tokens":
        raise GuardError("answer cut off at max_tokens: no result (nothing parsed)")
    text = next((b.text for b in msg.content if getattr(b, "type", "") == "text"), None)
    if text is None:
        raise GuardError(f"no text block in the answer (stop_reason {msg.stop_reason})")
    return {"sent": True, "result": json.loads(text), "model": msg.model,
            "request_id": getattr(msg, "_request_id", None),
            "usage": {"input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens}}


# --------------------------------------------------------------------------------------------- reports
def _md_review(claim_id, res):
    r = res["result"]
    out = [f"# Claude API review of {claim_id}: {r['overall_verdict']}", "",
           "Text-level review (the model saw only the text listed below; it cannot run code or read data). Findings "
           "are re-derived before adoption.", "", r["summary"], "", "## Findings"]
    for f in r["findings"]:
        out += [f"- **{f['item']}** -- {f['verdict']}: {f['issue']}", f"  > {f['quoted_evidence']}"]
    out += ["", "## Checks that need the data"] + [f"- {c}" for c in r["checks_needing_data"]]
    out += ["", "## Suggested wording"] + [f"- {s}" for s in r["suggested_wording"]]
    return "\n".join(out) + "\n"


def _md_summary(name, res):
    r = res["result"]
    out = [f"# Run-log summary: {name} ({r['status']})", "", r["summary"], "", "## Key numbers"]
    out += [f"- {k['name']}: {k['value']}  (`{k['line']}`)" for k in r["key_numbers"]]
    out += ["", "## Anomalies"] + [f"- {a['what']} -- {a['why_it_matters']}  (`{a['line']}`)" for a in r["anomalies"]]
    out += ["", "## Next steps"] + [f"- {s}" for s in r["next_steps"]]
    return "\n".join(out) + "\n"


def _write(stem: str, md: str, record: dict) -> str:
    os.makedirs(os.path.join(ROOT, OUT_DIR), exist_ok=True)
    base = os.path.join(ROOT, OUT_DIR, f"{stem}_{dt.datetime.now():%Y%m%d_%H%M%S}")
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(md)
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2)
    return base


def _manifest(sources: dict) -> list:
    return [{"source": k, "chars": len(v), "sha256": hashlib.sha256(v.encode("utf-8")).hexdigest()}
            for k, v in sources.items()]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("review", help="adversarial text-level review of a registered claim")
    r.add_argument("claim_id")
    r.add_argument("--include", nargs="*", default=[], help="extra text sources, path or path:a-b")
    r.add_argument("--registry", default="docs/CLAIMS_REGISTRY.md")
    r.add_argument("--draft", default="docs/drafts/PAPER_DRAFT_2026-12-01.md")
    r.add_argument("--send", action="store_true", help="actually call the API (billed)")
    s = sub.add_parser("summarize", help="summarize one run log")
    s.add_argument("log")
    s.add_argument("--send", action="store_true", help="actually call the API (billed)")
    a = ap.parse_args(argv)

    try:
        if a.cmd == "review":
            sec = registry_section(load_source(a.registry), a.claim_id)
            paras = draft_paragraphs(load_source(a.draft), a.claim_id)
            sources = {spec: load_source(spec) for spec in a.include}
            req = build_review_request(a.claim_id, sec, paras, sources)
            sent = {f"{a.registry}#{a.claim_id}": sec, **{f"{a.draft}#para{i + 1}": p for i, p in enumerate(paras)},
                    **sources}
            stem, render = f"review_{a.claim_id}", lambda res: _md_review(a.claim_id, res)
        else:
            text = load_source(a.log)
            req, sent = build_summary_request(a.log, text), {a.log: text}
            stem = "logsum_" + re.sub(r"\W+", "_", os.path.splitext(os.path.basename(a.log))[0])
            render = lambda res: _md_summary(a.log, res)  # noqa: E731
    except GuardError as e:
        print(f"REFUSED: {e}")
        return 2

    man = _manifest(sent)
    print("Would send (text only):" if not a.send else "Sending (text only):")
    for m in man:
        print(f"  {m['source']}  {m['chars']:,} chars  sha256 {m['sha256'][:12]}")
    try:
        res = run(req, send=a.send)
    except GuardError as e:
        print(f"NO RESULT: {e}")
        return 3
    if not res["sent"]:
        print(f"Dry run: ~{res['input_tokens_est']:,} input tokens (~${res['input_cost_est_usd']}); {res['note']}. "
              f"Add --send to call {MODEL}.")
        return 0
    base = _write(stem, render(res), {"model": res["model"], "request_id": res["request_id"], "usage": res["usage"],
                                      "sources": man, "result": res["result"]})
    print(render(res))
    print(f"wrote {base}.md / .json  (usage {res['usage']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
