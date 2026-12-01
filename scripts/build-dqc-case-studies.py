#!/usr/bin/env python3
"""Build Portfolio Website/data/case-studies.json from the Data Quality Checker's own engines.

The checker repository is private and is NOT modified: this script imports its
modules from a read-only clone and runs them on the synthetic sample files that
ship with it. Every table on evaluation.html is produced here, so the published
numbers always match what the engine actually returns.

    python scripts/build-dqc-case-studies.py <path-to-daniel-ai-data-quality-checker-clone>

Reviewer decisions in Case Study B are entered by this script for the
demonstration (exactly as a reviewer would enter them in the app's review
queue) and are labelled as such on the page.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HUB = Path(__file__).resolve().parent.parent
OUT = HUB / "Portfolio Website" / "data" / "case-studies.json"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    dqc = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(dqc))
    from src.tabular import load_table  # noqa: E402  (imported from the clone)
    from src import scanner, cleaning, evaluation  # noqa: E402

    def git(*args: str) -> str:
        return subprocess.check_output(["git", "-C", str(dqc), *args], text=True).strip()

    source = {"commit": git("rev-parse", "--short", "HEAD"), "date": git("log", "-1", "--format=%cd", "--date=short"),
              "branch": "dev"}

    def table(rel: str):
        rows, cols = load_table((dqc / rel).read_bytes(), Path(rel).name)
        return rows, cols

    # ---------------------------------------------------------------- Case A
    rel_a = "samples/automation/messy_customers.csv"
    rows_a, cols_a = table(rel_a)
    scan = scanner.scan(rows_a)
    issues = scan["issues"]
    flagged = {(i["row"], c.strip()) for i in issues for c in str(i["column"]).split(",")}

    def not_flagged(row: int, col: str) -> bool:
        return (row, col) not in flagged

    # Reviewer follow-up: values a human should still question. Each is asserted
    # against the engine output so the page can never claim a gap that isn't one.
    gaps = [
        (3, "email", "ben.ortiz@gmial.com", "Likely domain typo (gmial → gmail). Syntax is valid, so syntax checks pass it; confirm with the source before changing."),
        (4, "status", "Inactve", "Misspelled status label; it would split counts by status in any pivot or report."),
        (4, "lifetime_value", "(45.00)", "Accounting-style negative. Because the column mixes $, commas and parentheses, it was profiled as text, so no numeric checks ran on the whole column."),
        (5, "phone", "555-234-567", "Only 9 digits, so not a complete North American number."),
        (5, "lifetime_value", "12,34", "Decimal comma or a missing digit? It needs the source's locale before it can be interpreted."),
        (5, "region", "SOUTH", "Case variant of South; only one of four region case variants was flagged."),
        (6, "name", "N/A", "Placeholder text standing in for a missing name. The cleaning step treats it as missing; the scan did not."),
        (11, "email", "MAILTO:hiro@example.test", "A copied mailto: prefix that will break mail merges."),
    ]
    for row, col, val, _ in gaps:
        actual = rows_a[row - 2][col]
        assert actual == val, (row, col, actual, val)
        assert not_flagged(row, col), f"gap claim is wrong: row {row} {col} WAS flagged"

    sev_rank = {"Definite error": 0, "Likely error": 1, "Needs review": 2}
    issue_rows = sorted(({"row": i["row"], "column": i["column"] if len(str(i["column"])) < 40 else "all columns",
                          "category": i["category"], "severity": i["severity"], "value": i["value"] if len(str(i["value"])) < 40 else "(entire record)",
                          "explanation": i.get("message", ""), "rule": i.get("rule", ""), "suggestion": i["suggestion"]} for i in issues),
                        key=lambda r: (sev_rank.get(r["severity"], 9), r["row"]))
    clean = cleaning.propose(rows_a)

    case_a = {
        "source": dict(source, file=rel_a),
        "input": {"columns": cols_a, "rows": [[r[c] for c in cols_a] for r in rows_a]},
        "kpis": {"records": scan["rows_checked"], "checks": len(scan["checks"]), "issues": scan["issues_found"],
                 "rowsFlagged": scan["rows_flagged"], "byCategory": scan["issues_by_category"],
                 "bySeverity": {s: sum(1 for i in issues if i["severity"] == s) for s in sev_rank}},
        "inferred": [{"column": c, "kind": v["kind"], "reason": v["reason"], "required": v["inferred_required"]}
                     for c, v in scan["inferred_columns"].items()],
        "issues": issue_rows,
        "cleaning": {"summary": clean["summary"], "changes": clean["changes"], "removals": clean["removals"]},
        "gaps": [{"row": r, "column": c, "value": v, "note": n} for r, c, v, n in gaps],
    }

    # ---------------------------------------------------------------- Case B
    rel_b = "samples/automation/ai_eval_responses.csv"
    rows_b, cols_b = table(rel_b)
    roles = {"id": "id", "prompt": "prompt", "response": "response_a", "response_b": "response_b",
             "reference": "reference", "rubric": "rubric", "constraints": "constraints"}
    # Pass 1: the app's default seed when an answer-key column is mapped (nonblank + exact_match).
    run1 = evaluation.evaluate(rows_b, {"columns": roles, "checks": evaluation.DEFAULT_CHECKS + [{"type": "exact_match"}]})
    # Pass 2: reviewer-refined rubric — the answer-key check that fits each question type, set per row.
    per_q = {"Q1": [{"type": "exact_match", "critical": True}], "Q4": [{"type": "numeric_match", "critical": True}],
             "Q5": [{"type": "choice_match", "critical": True}]}
    rows_b2 = [dict(r, rubric=json.dumps(per_q[r["id"]])) if r["id"] in per_q else dict(r) for r in rows_b]
    run2 = evaluation.evaluate(rows_b2, {"columns": roles, "checks": evaluation.DEFAULT_CHECKS})
    queue = evaluation.review_queue(run2)

    def words(t: str) -> int:
        return len(evaluation.words(t))

    by_id = {r["id"]: r for r in rows_b}
    assert words(by_id["Q6"]["response_a"]) <= 20 and words(by_id["Q8"]["response_b"]) <= 40
    assert "swimming" in by_id["Q3"]["response_b"].lower() and by_id["Q3"]["response_b"].count("- ") == 2
    demo_decisions = {
        ("Q3", "Model A"): ("pass", "Three practical, calm bullets (supervision, life jackets, CPR); forbidden word absent. Rubric met."),
        ("Q3", "Model B"): ("fail", "Instruction-following error: two bullets instead of three, and it uses the forbidden word \"swimming\". The advice itself is reasonable."),
        ("Q6", "Model A"): ("pass", f"{words(by_id['Q6']['response_a'])} words, within the 20-word limit; it covers the same four benefits as the reference. The borderline score comes from word-overlap scoring, not missing content."),
        ("Q8", "Model B"): ("pass", f"Plain, child-level wording; {words(by_id['Q8']['response_b'])} words, within the 40-word limit; accurate at that level of simplification."),
    }
    decisions = {}
    for q in queue:
        d = demo_decisions.get((q["id"], q["model"]))
        assert d, f"no demonstration decision for queue item {q}"
        decisions[f"{q['row']}:{q['model']}"] = {"decision": d[0], "notes": d[1]}
    final = evaluation.flat_results(run2, decisions)

    def compact(result):
        return [{"id": i["id"], "model": i["label"], "status": i["status"], "score": i["score"],
                 "failed": i["failed"], "review": i["review_reasons"]} for i in result["items"]]

    def model_summary(result):
        return {m: {k: v for k, v in s.items() if k != "check_pass_rates"} for m, s in result["summary"]["models"].items()}

    case_b = {
        "source": dict(source, file=rel_b),
        "input": [{k: r[k] for k in cols_b} for r in rows_b],
        "run1": {"config": "Response not blank (critical) + exact match against the answer key — the app's default when an answer-key column is mapped. Prompt-instruction detection on.",
                 "items": compact(run1), "summary": model_summary(run1), "comparison": run1["summary"].get("comparison")},
        "rubricChanges": [
            {"id": "Q1", "check": "exact_match (critical)", "why": "The prompt demands a one-word answer, so an exact match is the right test."},
            {"id": "Q4", "check": "numeric_match (critical)", "why": "Arithmetic: compare the final number, not the wording around it."},
            {"id": "Q5", "check": "choice_match (critical)", "why": "Multiple choice: \"B) Mars\" and \"B\" are the same answer, but exact match failed it."},
            {"id": "Q6", "check": "token_f1 only (as authored in the dataset)", "why": "An open-ended summary can't be judged by exact match, so the global exact-match check was removed."},
        ],
        "run2": {"items": compact(run2), "summary": model_summary(run2), "comparison": run2["summary"].get("comparison")},
        "queue": queue,
        "final": final,
        "exportColumns": list(final[0].keys()),
    }

    OUT.write_text(json.dumps({"generated": "2026-12-01", "caseA": case_a, "caseB": case_b}, indent=1, ensure_ascii=False, default=str),
                   encoding="utf-8")
    print(f"wrote {OUT.relative_to(HUB)}  (checker {source['commit']} {source['date']})")
    print("A:", case_a["kpis"]["issues"], "issues /", case_a["kpis"]["rowsFlagged"], "rows;", len(gaps), "reviewer gaps verified")
    print("B run1:", case_b["run1"]["summary"]); print("B run2:", case_b["run2"]["summary"]); print("queue:", len(queue))
    return 0


if __name__ == "__main__":
    sys.exit(main())
