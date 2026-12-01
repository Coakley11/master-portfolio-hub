#!/usr/bin/env python3
"""Reproduce the Data Quality Checker defects listed in QA Trackers/dqc-defect-tracker.md.

Read-only: imports the checker's modules from a clone and calls them on small
synthetic inputs. Nothing in the checker repository is modified.

    python scripts/dqc-defect-repro.py <path-to-daniel-ai-data-quality-checker-clone>

Each case prints ACTUAL behaviour and whether it still REPRODUCES. A case that
stops reproducing after a fix prints FIXED. Exit code = number of cases still
reproducing (0 means all fixed).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    dqc = Path(sys.argv[1]).resolve()
    sys.path.insert(0, str(dqc))
    from src import scanner, evaluation, cleaning  # noqa: E402

    commit = subprocess.check_output(["git", "-C", str(dqc), "rev-parse", "--short", "HEAD"], text=True).strip()
    print(f"Data Quality Checker @ {commit}\n")
    results = []

    def case(cid, title, reproduces, actual):
        results.append((cid, reproduces))
        print(f"{'REPRODUCES' if reproduces else 'FIXED     '}  {cid}  {title}\n            actual: {actual}\n")

    def scan_issues(rows):
        return scanner.scan(rows)["issues"]

    def flagged(issues, row, col):
        return [i for i in issues if i["row"] == row and col in str(i["column"]).split(", ")]

    # DQC-001 — review-band boundary decided by floating-point error
    cfg = evaluation.validate_config({"columns": {"response": "r"}, "pass_threshold": 0.8, "review_band": 0.05,
                                      "checks": [{"type": "token_f1", "threshold": 0.0}]})
    diff = 0.85 - 0.80
    in_band = abs(0.85 - cfg["pass_threshold"]) < cfg["review_band"]
    case("DQC-001", "Score exactly at threshold + band is routed to review", in_band,
         f"abs(0.85 - 0.80) = {diff!r}; strict '<' band test → {in_band} (0.75 → {abs(0.75 - 0.80) < 0.05})")
    # Real engine path: 3 of 4 equal-weight checks pass → 0.75 at default settings
    three_of_four = evaluation.evaluate([{"r": "hello world"}], {"columns": {"response": "r"}, "checks": [
        {"type": "nonblank"}, {"type": "min_words", "value": 1}, {"type": "contains", "value": "hello"}, {"type": "contains", "value": "zzz"}]})
    it = three_of_four["items"][0]
    print(f"            engine, defaults (0.80 ± 0.05): 3 of 4 checks → score {it['score']} → status {it['status']!r} "
          f"(0.85 under the same settings is sent to review)")
    from decimal import Decimal as D
    route = lambda s, t, b: "review" if abs(s - t) < b else ("pass" if s >= t else "fail")
    exact = lambda s, t, b, inc: "review" if (abs(D(str(s)) - D(str(t))) <= D(str(b)) if inc else abs(D(str(s)) - D(str(t))) < D(str(b))) else ("pass" if D(str(s)) >= D(str(t)) else "fail")
    settings = [(round(0.5 + 0.05 * i, 2), b) for i in range(10) for b in (0.01, 0.02, 0.05, 0.1)]
    grid = [round(i / 10000, 4) for i in range(10001)]
    excl = sum(route(s, t, b) != exact(s, t, b, False) for t, b in settings for s in grid)
    incl = sum(route(s, t, b) != exact(s, t, b, True) for t, b in settings for s in grid)
    print(f"            sweep, {len(settings)} settings × {len(grid)} scores: {incl} decisions differ from the documented "
          f"inclusive band (auto-decided instead of reviewed); {excl} differ from an exact exclusive band")

    # DQC-002 — default answer-key check is exact_match; correct answers fail
    rows = [{"id": "Q5", "prompt": "Which planet is the Red Planet? A) Venus B) Mars", "a": "B) Mars", "ref": "B"},
            {"id": "Q6", "prompt": "Summarise the benefits of sleep in at most 20 words.",
             "a": "Sleep restores the body, consolidates memory, supports mood, and strengthens immune function.",
             "ref": "Sleep restores the body and supports memory, mood and immunity."}]
    seed = evaluation.DEFAULT_CHECKS + [{"type": "exact_match"}]  # what evaluation_ui seeds when a reference column is mapped
    res = evaluation.evaluate(rows, {"columns": {"id": "id", "prompt": "prompt", "response": "a", "reference": "ref"}, "checks": seed})
    st = {i["id"]: (i["status"], i["failed"]) for i in res["items"]}
    case("DQC-002", "Default exact-match fails correct multiple-choice and free-text answers",
         st["Q5"][0] == "fail" or "Matches the answer key exactly" in st["Q6"][1], json.dumps(st))

    # Customer-file fixtures for the scanner cases (header = record 1)
    hdr = ["customer_id", "name", "email", "phone", "lifetime_value", "status", "region"]
    data = [
        ["C1", "Ann Lee", "ann@gmail.com", "(555) 234-5678", "$1,234.50", "Active", "North"],
        ["C2", "Ben Ortiz", "ben.ortiz@gmial.com", "555.234.9012", "980", "Active", "North"],
        ["C3", "Cy Park", "MAILTO:cy@example.test", "555-234-567", "(45.00)", "Inactve", "SOUTH"],
        ["C4", "Di Ruiz", "di@example.test", "555 345 6789", "12,34", "inactive", "South"],
        ["C5", "N/A", "ed@example.test", "555 456 7890", "310.256", "Active", "North"],
        ["C6", "Fay Ng", "fay@example.test", "555 456 7811", "75", "Active", "west"],
        ["C7", "Gus Ho", "gus@example.test", "555 456 7822", "2500", "Active", "West"],
    ]
    rows = [dict(zip(hdr, r)) for r in data]
    issues = scan_issues(rows)

    case("DQC-003", "Likely email-domain typo (gmial.com) not flagged by the scan", not flagged(issues, 3, "email"),
         f"scan findings for record 3 email: {flagged(issues, 3, 'email')}; cleaning helper suggests: {cleaning._domain_typo('gmial.com')!r}")
    case("DQC-004", "'MAILTO:' prefix accepted as a valid email", not flagged(issues, 4, "email"),
         f"valid_email('MAILTO:cy@example.test') = {scanner.valid_email('MAILTO:cy@example.test')}")
    case("DQC-005", "Nine-digit phone number accepted in a North American column", not flagged(issues, 4, "phone"),
         "phone rule accepts any 7–15 digits; '555-234-567' has 9")
    prof = scanner.scan(rows)["inferred_columns"]["lifetime_value"]["kind"]
    case("DQC-006", "Currency-formatted numeric column profiled as text, so numeric checks are skipped",
         prof == "text" and not any(i["column"] == "lifetime_value" for i in issues),
         f"lifetime_value profiled as {prof!r}; findings on it: {[i['value'] for i in issues if i['column'] == 'lifetime_value']}")
    case("DQC-007", "Case-only label variants not flagged when no form is 3x more common",
         not flagged(issues, 4, "region") and not flagged(issues, 7, "region"),
         f"region findings: {[(i['row'], i['value']) for i in issues if i['column'] == 'region']}")
    case("DQC-008", "Misspelled rare category ('Inactve') not flagged", not flagged(issues, 4, "status"),
         f"status findings: {[(i['row'], i['value'], i['rule']) for i in issues if i['column'] == 'status']}")
    case("DQC-009", "Placeholder 'N/A' counts as present in the scan but as missing in cleaning",
         not flagged(issues, 6, "name") and any(c["row"] == 6 and c["column"] == "name" for c in cleaning.propose(rows)["changes"]),
         "scan: no finding for record 6 name; cleaning: proposes N/A → blank (missing token)")

    wrong = [i for i in flagged(issues, 5, "status") if i["rule"] == "possible_spelling"]
    case("DQC-010", "Spelling rule suggests an antonym: correctly spelled 'inactive' → 'Active'", bool(wrong),
         f"record 5 status: {[(i['value'], i['suggestion']) for i in wrong]}")

    # DQC-011 — sign-in shows a credentials message for a configuration error, and logs nothing
    import inspect
    import re as _re
    try:
        from src.access import auth_configuration
        auth_configuration({})
        cfg_error = None
    except ValueError as exc:
        cfg_error = str(exc)
    app_src = (dqc / "app.py").read_text(encoding="utf-8")
    h0 = app_src.index("def enter_suite")
    handler = app_src[h0:app_src.index("identity = st.session_state.get('_identity')", h0)]
    swallows = "except Exception:" in handler and not _re.search(r"\blogging\.|\blogger\.|\bprint\(|\.exception\(|\bst\.exception\(",
                                                                    handler.split("except Exception:")[1])
    generic = "Check your credentials and Suite authentication configuration" in app_src
    case("DQC-011", "Unconfigured sign-in reported as a credentials problem; cause not logged",
         bool(cfg_error) and swallows and generic,
         f"auth_configuration with empty settings raises {cfg_error!r}; enter_suite catches every exception without logging; "
         f"the user sees 'Unable to sign in. Check your credentials and Suite authentication configuration.'")

    still = sum(1 for _, r in results if r)
    print(f"{still} of {len(results)} cases still reproduce at {commit}.")
    return still


if __name__ == "__main__":
    sys.exit(main())
