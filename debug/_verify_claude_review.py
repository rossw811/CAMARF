"""Offline proof for claude_review.py (no network, no credentials).

1. Licensed-data guard: files outside the allow-list (output/, *.parquet, caches) are refused.
2. Licensed-data guard: text with many date-indexed numeric rows (a price/data dump) is refused, not trimmed;
   an ordinary run log (dates + integer counts, a few stat rows) passes.
3. No silent truncation: a file over the size cap is refused unless a line range is given.
4. path:a-b line ranges are applied exactly (1-based, inclusive).
5. Registry extraction returns exactly the "## C-006 ..." section up to the next "## C-" heading.
6. Draft extraction returns every paragraph citing [C-006 (and only those).
7. Request assembly: model claude-opus-5-5, adaptive thinking, JSON-schema output, server-side fallbacks; the
   instruction that the model cannot read data is present; nothing is sent without --send (dry run).
8. A refusal or max_tokens stop is reported as an error, never parsed as a verdict.
Run: python debug/_verify_claude_review.py
"""
import json
import os
import sys
import tempfile
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import claude_review as CR  # noqa: E402

RES = []


def check(name, ok, detail=""):
    RES.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}")


def refused(fn, *a, **k):
    try:
        fn(*a, **k)
        return False
    except CR.GuardError:
        return True


tmp = tempfile.mkdtemp()
os.makedirs(os.path.join(tmp, "logs"), exist_ok=True)
os.makedirs(os.path.join(tmp, "output", "research"), exist_ok=True)
os.makedirs(os.path.join(tmp, "docs"), exist_ok=True)


def w(rel, text):
    p = os.path.join(tmp, rel)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return rel


# 1. allow-list
w("output/research/x.log", "fine text\n")
w("docs/a.parquet", "PAR1")
check("1 output/ refused", refused(CR.load_source, "output/research/x.log", root=tmp))
check("1b .parquet refused", refused(CR.load_source, "docs/a.parquet", root=tmp))
check("1c path escaping the repo refused", refused(CR.load_source, "../etc/passwd", root=tmp))

# 2. data-dump detector
dump = "".join(f"2015-03-{d:02d} 101.25 99.80 100.10 1234567.0\n" for d in range(1, 29)) * 2
w("logs/dump.log", "header\n" + dump)
check("2 price-row dump refused", refused(CR.load_source, "logs/dump.log", root=tmp))
runlog = ("2026-12-13 13:24:58 start: 9e0bf4733 chain\n"
          + "".join(f"2026-12-13 14:{m:02d}:00  INFO pnl_dollar: 2 of 4425 trades priced\n" for m in range(50))
          + "{'pool': 'pit_k1_dyn', 'split': 0.5, 'cutoff': '2015-01-30', 'dsr': 4.59e-07, 'pbo': 0.1726}\n" * 8)
w("logs/run.log", runlog)
txt = CR.load_source("logs/run.log", root=tmp)
check("2b ordinary run log passes", "pit_k1_dyn" in txt and txt.count("\n") >= 50)

stats = "".join(f"2026-07-11 23:38:55  INFO  P{i}/Q@1h  EG=0.026  KPSS=0.442  PO=0.000  n=3\n" for i in range(60))
w("logs/stats.log", stats)
check("2c timestamped statistics lines pass (log timestamp is not a data date)",
      not refused(CR.load_source, "logs/stats.log", root=tmp))
dump2 = "".join(f"2026-07-11 23:38:55  INFO  2015-03-{d:02d} 101.25 99.80 100.10\n" for d in range(1, 29))
w("logs/dump2.log", dump2)
check("2d data rows after a log timestamp still refused", refused(CR.load_source, "logs/dump2.log", root=tmp))

# 3. size cap, 4. ranges
big = "".join(f"line {i}\n" for i in range(1, 200001))
w("logs/big.log", big)
check("3 oversized file refused (no silent truncation)", refused(CR.load_source, "logs/big.log", root=tmp))
part = CR.load_source("logs/big.log:10-12", root=tmp)
check("4 line range exact", part.splitlines() == ["line 10", "line 11", "line 12"], repr(part[:40]))

# 5. registry extraction
reg = ("# Claims registry\n\n## C-005 — other\n- x\n\n## C-006 — Strategy search\n- first\n- second\n\n"
       "## C-007 — next\n- y\n")
sec = CR.registry_section(reg, "C-006")
check("5 registry section exact", sec.startswith("## C-006") and "second" in sec and "C-007" not in sec
      and "C-005" not in sec, repr(sec))

# 6. draft paragraphs
draft = ("Intro para.\n\nA para citing [C-006] here\nover two lines.\n\nUnrelated [C-0060] para.\n\n"
         "Another [C-006, Amendment 8] cite.\n")
paras = CR.draft_paragraphs(draft, "C-006")
check("6 draft paragraphs", len(paras) == 2 and "two lines" in paras[0] and "Amendment 8" in paras[1], str(paras))

# 7. request assembly + dry run
req = CR.build_review_request(claim_id="C-006", registry_text=sec, draft_paras=paras,
                              sources={"logs/run.log": txt})
check("7 model/thinking/format/fallbacks",
      req["model"] == "claude-opus-5-5" and req["thinking"] == {"type": "adaptive"}
      and req["output_config"]["format"]["type"] == "json_schema"
      and req["fallbacks"] == "default" and "server-side-fallback-2026-07-01" in req["betas"])
body = json.dumps(req)
check("7b says it cannot read data", "cannot" in req["system"].lower() and "data" in req["system"].lower())
check("7c sources included verbatim", "pit_k1_dyn" in body and "first" in body)


class Boom:
    def __getattr__(self, k):
        raise AssertionError("network touched in dry run")


out = CR.run(req, client=Boom(), send=False)
check("7d dry run sends nothing", out["sent"] is False)


# 8. stop reasons
def fake(stop, text='{"overall_verdict": "HOLDS"}'):
    msg = SimpleNamespace(stop_reason=stop, stop_details=None, model="claude-opus-5-5",
                          content=[SimpleNamespace(type="text", text=text)],
                          usage=SimpleNamespace(input_tokens=1, output_tokens=1))

    class S:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def get_final_message(self):
            return msg

    return SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(stream=lambda **k: S())))


check("8 refusal is an error", refused(CR.run, req, client=fake("refusal"), send=True))
check("8b max_tokens is an error", refused(CR.run, req, client=fake("max_tokens"), send=True))
ok = CR.run(req, client=fake("end_turn"), send=True)
check("8c end_turn parsed", ok["sent"] and ok["result"]["overall_verdict"] == "HOLDS")

print(f"\n{sum(RES)}/{len(RES)} passed")
sys.exit(0 if all(RES) else 1)
