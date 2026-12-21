#!/usr/bin/env python3
"""Browser verification of the portfolio site (desktop + mobile).

Serve the site first:  cd "Portfolio Website" && python -m http.server 9890 --bind 127.0.0.1
Then run:              python scripts/verify-site-browser.py [OUTDIR] [--view desktop|mobile] [--pages old|business]
(split by view and page group to run the parts side by side)

Checks every page for console errors, horizontal overflow, broken images, empty
render containers and required text; checks the mobile menu; writes full-page
screenshots and a JSON report to OUTDIR (default: verification/<date>).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from playwright.sync_api import sync_playwright

HUB = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?", default=str(HUB / "verification" / date.today().isoformat()))
ap.add_argument("--view", choices=["desktop", "mobile"])
ap.add_argument("--pages", choices=["old", "business"])
ap.add_argument("--base", default="http://127.0.0.1:9890/")
ARGS = ap.parse_args()
OUT, BASE = Path(ARGS.out), ARGS.base
PROJECTS = ["daniel-ai-data-quality-checker", "baseball-stat-app", "ai-music-practice-coach", "daniel-ai-robotics",
            "investment-portfolio-analyzer", "daniel-ai-command-center", "applied-mathematical-intelligence",
            "nba-playoff-companion-ai", "future-lens-ai-transition-simulator"]
PAGES = {
    "index.html": ["Outsource your data", "Business Services", "Data quality checking", "Radiology practices", "Daniel Cohen", "AI Data Quality Checker", "Quality Assurance", "Daniel AI Suite", "Request a Paid Pilot"],
    "evaluation.html": ["Case Study A", "Case Study B", "Portfolio demonstration", "Definite error", "Reviewer decision", "sign test"],
    "qa.html": ["Real examples, by product", "Bobby Witt", "Ebmaj7", "Account isolation verified"],
    "resume.html": [], "resume-preview.html": ["Montfort"], "career-profile.html": ["Founder of Daniel AI Suite", "Roles I'm Seeking", "15–20 hours"],
    "executive-summary.html": ["15–20"], "contact.html": ["Request a Quote", "Outsource a Project", "Individual roles", "Résumé"], "sql-excel.html": [],
}
PAGES.update({f"project.html?id={p}": ["Capabilities by verification status"] for p in PROJECTS})
for p in PROJECTS[:4]:
    PAGES[f"project.html?id={p}"].append("How it's built")
PAGES["project.html?id=daniel-ai-data-quality-checker"].append("Improvement backlog")
PAGES["evaluation.html"].append("Limitations I found")
CTAS = ["Request a Demonstration", "Request a Quote", "Outsource a Project", "Discuss a Recurring Service Arrangement", "Request a Paid Pilot"]
DEMOS = ["demo-data-quality.html", "demo-documents.html", "demo-excel-automation.html", "demo-reconciliation.html", "demo-radiology.html", "demo-reporting.html"]
INDUSTRIES = [f"industry-{k}.html" for k in ("radiology", "medical-billing", "medical-examinations", "insurance", "accounting", "law-firms", "data-processing", "ecommerce", "retail", "small-business")]
BUSINESS = {"services.html": ["Available now", "Set up per client", "In development", "How your data is handled"] + CTAS, "demos.html": ["How the results were measured"] + CTAS}
BUSINESS.update({p: ["Real engine output", "How the run was done", "Estimate your time saving", "estimated saving"] + CTAS for p in DEMOS})
BUSINESS.update({p: ["Work you can hand over", "A sensible first pilot"] + CTAS for p in INDUSTRIES})
PAGES = {**({} if ARGS.pages == "business" else PAGES), **({} if ARGS.pages == "old" else BUSINESS)}


def run_demo(page):
    """Run the walkthrough, open every tab, page through a table, and check that each tab shows content and every download exists."""
    problems = []
    page.click("#demo-run")
    page.wait_for_function("() => document.querySelector('#demo-run').textContent === 'Replay'", timeout=15000)
    tabs = page.query_selector_all(".demo-tabs button")
    links = set()
    for i, tab in enumerate(tabs):
        tab.click()
        page.wait_for_timeout(120)
        text = page.inner_text("#demo-panel")
        if len(text) < 60:
            problems.append(f"tab {i} nearly empty")
        problems += [f"tab {i} ARTIFACT:{a}" for a in ("[object Object]", "undefined", "NaN") if a in text]
        if page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth") > 1:
            problems.append(f"tab {i} overflows")
        links |= set(page.evaluate("() => [...document.querySelectorAll('#demo-panel a[href]')].map(a => a.href)"))
        chip = page.query_selector("#demo-panel .chip:nth-child(2)")
        if chip:
            chip.click()
            if not page.query_selector("#demo-panel tbody tr"):
                problems.append(f"tab {i} filter shows nothing")
    problems += [f"download {l} -> {r.status}" for l in sorted(links) if not (r := page.request.get(l)).ok]
    return problems, len(tabs), len(links)


def check(page, url, needles):
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE + url, wait_until="networkidle")
    page.wait_for_timeout(500)
    page.evaluate("() => new Promise(r => { let y = 0; const s = () => { window.scrollBy(0, 800); y += 800; if (y < document.body.scrollHeight) setTimeout(s, 40); else r(); }; s(); })")
    page.wait_for_timeout(600)
    text = page.inner_text("body")
    broken = page.evaluate("() => [...document.images].filter(i => i.getAttribute('src') && i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'))")
    overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    clipped = page.evaluate("""() => { const vw = window.innerWidth; return [...document.querySelectorAll('main p, main h1, main h2, main h3, main li')]
        .filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > vw + 1 && !e.closest('.table-wrap'); }).length; }""")
    overflow = max(overflow, clipped)  # text running past the viewport counts as overflow
    missing = [n for n in needles if n.lower() not in text.lower()]
    # Rendering artifacts that mean a template received the wrong data type
    missing += [f"ARTIFACT:{a}" for a in ("[object Object]", "undefined", "NaN%", " NaN ") if a in text]
    return {"console_errors": errors, "broken_images": broken, "overflow_px": overflow, "missing_text": missing,
            "images": page.evaluate("() => document.images.length")}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    report, failures = {}, 0
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for label, ctx_args in ((l, c) for l, c in (("desktop", {"viewport": {"width": 1366, "height": 900}}),
                                ("mobile", {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True, "device_scale_factor": 2})) if ARGS.view in (None, l)):
            ctx = browser.new_context(**ctx_args)
            for url, needles in PAGES.items():
                page = ctx.new_page()
                r = check(page, url, needles)
                name = url.replace("project.html?id=", "project-").replace(".html", "")
                page.screenshot(path=str(OUT / f"{label}-{name}.png"), full_page=True)
                if url in DEMOS:
                    r["demo_problems"], r["demo_tabs"], r["demo_links"] = run_demo(page)
                    r["missing_text"] += r["demo_problems"]
                ok = not r["console_errors"] and not r["broken_images"] and r["overflow_px"] <= 1 and not r["missing_text"]
                failures += 0 if ok else 1
                report[f"{label}:{url}"] = dict(r, ok=ok)
                print(f"{'OK  ' if ok else 'FAIL'} {label:7} {url:55} imgs={r['images']:2} overflow={r['overflow_px']}"
                      + (f" errors={r['console_errors'][:2]}" if r["console_errors"] else "")
                      + (f" broken={r['broken_images']}" if r["broken_images"] else "")
                      + (f" missing={r['missing_text']}" if r["missing_text"] else ""))
                page.close()
            if label == "mobile" and ARGS.pages != "business":  # mobile menu opens and links are reachable
                page = ctx.new_page(); page.goto(BASE + "index.html", wait_until="networkidle")
                page.click(".nav-toggle"); page.wait_for_timeout(300)
                visible = page.is_visible(".nav-links a[href='evaluation.html']")
                expanded = page.get_attribute(".nav-toggle", "aria-expanded")
                report["mobile:menu"] = {"evaluation_link_visible": visible, "aria_expanded": expanded, "ok": visible and expanded == "true"}
                print(("OK  " if visible and expanded == "true" else "FAIL") + f" mobile  nav menu opens (aria-expanded={expanded}, link visible={visible})")
                failures += 0 if visible else 1
                page.close()
            ctx.close()
        browser.close()
    (OUT / f"report{'-' + ARGS.view if ARGS.view else ''}{'-' + ARGS.pages if ARGS.pages else ''}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\n{len(report)} checks, {failures} failing. Reports in {OUT}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
