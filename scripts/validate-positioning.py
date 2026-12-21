#!/usr/bin/env python3
"""Validate site positioning, accuracy guardrails, links and screenshots.

December 2026 positioning: AI quality evaluation, data quality and analytics, plus
founder / product-owner work on Daniel AI Suite. Product-management language is now
allowed, but these factual guardrails remain:

* Employment history stays factual; Daniel AI Suite is never listed as employment.
* AI evaluation is framed as project work, not prior paid employment.
* No claims that unverified or planned features are live (billing, physical robot,
  sheet-music analysis, an LLM-based AMI, multiplayer production-readiness).
* No salary figures; availability states remote part-time and 15–20 hours/week.
* Every referenced screenshot exists; private repositories expose no GitHub links.

Run from anywhere: python scripts/validate-positioning.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "Portfolio Website"
HEADLINE_PARTS = ["AI Quality Evaluation", "Data Quality & Analytics", "Product Management", "Founder of Daniel AI Suite"]

# Over-claims the portfolio must never make (regex, case-insensitive).
BANNED = [
    r"subscriptions? (are|is) (now )?live", r"paid subscribers", r"\brevenue of\b", r"customers? (use|rely)",
    r"physical (humanoid )?robot (has been|was) (built|constructed)", r"robot (can|is able to) walk",
    r"AMI (analy[sz]es|reads) (your )?(uploaded )?sheet music", r"AMI is (an|a large) language model",
    r"multiplayer is (fully )?production[- ]ready", r"\$\d{2,3},?\d{3}\b",
    r"salary (expectation|requirement|range)|(expected|desired) salary",
    r"AI Evaluation & Response Review", r"years? as an AI evaluator", r"hand-?coded (every|all)",
    r"1,242 tests", r"151 automated test modules", r"circle of fifths option",
    # Benchmark excluded until provenance is confirmed; never imply 100% detection
    r"26\s*/\s*26", r"26 of 26", r"100\s?% (detection|accuracy|recall)", r"detects (all|every) (data[- ]quality )?(error|problem|issue)",
    # Business pages: no compliance, guarantee or customer claims
    r"HIPAA[- ](compliant|certified|ready)", r"guaranteed? (accuracy|results|savings)", r"error[- ]free", r"trusted by", r"our (customers|clients) (say|include)", r"SOC ?2",
    r"about 80 curated", r"7 of 7 records",
]
SCAN = [p.name for p in sorted(SITE.glob("services.html")) + sorted(SITE.glob("demo*.html")) + sorted(SITE.glob("industry-*.html"))] + ["js/demo.js"] + ["index.html", "evaluation.html", "qa.html", "project.html", "resume.html", "career-profile.html",
        "executive-summary.html", "contact.html", "data/projects.json", "data/case-studies.json",
        "js/main.js", "js/resume-pages.js", "js/project-detail.js", "js/evaluation.js"]


def main() -> int:
    errors: list[str] = []
    data = json.loads((SITE / "data/projects.json").read_text(encoding="utf-8"))
    site, pos = data["site"], data.get("positioning", {})

    if pos.get("headlineParts") != HEADLINE_PARTS:
        errors.append(f"positioning.headlineParts changed: {pos.get('headlineParts')!r}")
    avail = json.dumps(pos.get("availability", {}), ensure_ascii=False) + site.get("availability", "")
    for needle in ("remote", "part-time", "15–20"):
        if needle not in avail:
            errors.append(f"availability must mention {needle!r}")

    for rel in SCAN:
        text = (SITE / rel).read_text(encoding="utf-8")
        for pat in BANNED:
            if rel.startswith("demo-") and pat.startswith(r"\$"):
                continue  # fictional invoice and sales totals, not salary figures
            for m in re.finditer(pat, text, flags=re.I):
                before = text[max(0, m.start() - 16):m.start()].lower()
                if re.search(r"\b(no|not|never)\b[^.]*$|n't\s*$", before):
                    continue  # negated statement, e.g. "no paid subscriptions are live"
                line = text.count("\n", 0, m.start()) + 1
                errors.append(f"{rel}:{line}: banned over-claim /{pat}/: {m.group(0)!r}")

    # Factual employment history vs. independent projects
    exp = data["resume"]["experience"]
    titles = " | ".join(f"{e['title']} {e['organization']} {e['period']}" for e in exp)
    montfort = next((e for e in exp if "Montfort" in e["organization"]), None)
    if not montfort or "2026" not in montfort["period"] or "Present" in montfort["period"]:
        errors.append("Montfort Academy must be dated 2024-2026 (ended)")
    for needle in ("Village Copier", "CureMD", "Independent Tutoring Business"):
        if needle not in titles:
            errors.append(f"employment history missing: {needle}")
    if "Daniel AI Suite" in titles or "Founder" in titles:
        errors.append("Daniel AI Suite must not be listed as employment; use resume.independentProjects")
    ip = data["resume"].get("independentProjects")
    if not ip or not ip.get("note", "").startswith("Independent software product development"):
        errors.append("resume.independentProjects must be labelled as independent software product development")

    # Resume link and label
    if not (SITE / site["resumePdf"]).exists():
        errors.append(f"resume PDF missing: {site['resumePdf']}")
    if "Résumé (PDF)" not in (SITE / "js/main.js").read_text(encoding="utf-8"):
        errors.append("main.js lacks the 'Résumé (PDF)' label")

    # Projects: status, screenshots, private repos
    valid_status = {"live", "dev", "await", "proto", "planned"}
    for repo in data["repos"]:
        rid = repo["id"]
        if repo.get("statusKey") not in valid_status:
            errors.append(f"{rid}: statusKey missing or invalid")
        for shot in repo.get("screenshots", []):
            src = shot if isinstance(shot, str) else shot.get("src", "")
            if not (SITE / src).exists():
                errors.append(f"{rid}: missing screenshot {src}")
            if isinstance(shot, dict) and shot.get("status") and shot["status"] not in valid_status:
                errors.append(f"{rid}: bad screenshot status {shot['status']}")
        if repo.get("private") and (repo.get("github") or repo.get("readme")):
            errors.append(f"{rid}: private repository must not expose GitHub links")
        if repo.get("github") and not repo["github"].startswith("https://github.com/Coakley11/"):
            errors.append(f"{rid}: unexpected github link")
        for g in repo.get("featureStatus", []):
            if g.get("status") not in valid_status:
                errors.append(f"{rid}: featureStatus group with invalid status {g.get('status')}")

    major = ["daniel-ai-data-quality-checker", "baseball-stat-app", "ai-music-practice-coach", "daniel-ai-robotics"]
    for rid in major:
        repo = next(r for r in data["repos"] if r["id"] == rid)
        n = len(repo.get("screenshots", []))
        if n and not 3 <= n <= 10:
            errors.append(f"{rid}: expected 3–10 screenshots, has {n}")

    print("headline:", " · ".join(pos.get("headlineParts", [])))
    print("screenshots:", {r["id"]: len(r.get("screenshots", [])) for r in data["repos"]})
    if errors:
        print(f"FAILED ({len(errors)}):")
        for e in errors:
            print(" -", e)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
