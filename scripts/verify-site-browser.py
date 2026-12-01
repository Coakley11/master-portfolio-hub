#!/usr/bin/env python3
"""Browser verification of the portfolio site (desktop + mobile).

Serve the site first:  cd "Portfolio Website" && python -m http.server 9890 --bind 127.0.0.1
Then run:              python scripts/verify-site-browser.py [OUTDIR]

Checks every page for console errors, horizontal overflow, broken images, empty
render containers and required text; checks the mobile menu; writes full-page
screenshots and a JSON report to OUTDIR (default: verification/<date>).
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:9890/"
HUB = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HUB / "verification" / date.today().isoformat()
PROJECTS = ["daniel-ai-data-quality-checker", "baseball-stat-app", "ai-music-practice-coach", "daniel-ai-robotics",
            "investment-portfolio-analyzer", "daniel-ai-command-center", "applied-mathematical-intelligence",
            "nba-playoff-companion-ai", "future-lens-ai-transition-simulator"]
PAGES = {
    "index.html": ["Daniel Cohen", "15–20 hours", "Roles I'm Seeking", "AI Data Quality Checker", "Quality Assurance", "Daniel AI Suite", "Founder", "Résumé (PDF)"],
    "evaluation.html": ["Case Study A", "Case Study B", "Portfolio demonstration", "Definite error", "Reviewer decision", "sign test"],
    "qa.html": ["Real examples, by product", "Bobby Witt", "Ebmaj7", "Account isolation verified"],
    "resume.html": [], "resume-preview.html": ["Montfort"], "career-profile.html": ["Founder of Daniel AI Suite"],
    "executive-summary.html": ["15–20"], "contact.html": ["Send email", "Roles I'm seeking"], "sql-excel.html": [],
}
PAGES.update({f"project.html?id={p}": ["Capabilities by verification status"] for p in PROJECTS})
for p in PROJECTS[:4]:
    PAGES[f"project.html?id={p}"].append("How it's built")
PAGES["project.html?id=daniel-ai-data-quality-checker"].append("Improvement backlog")
PAGES["evaluation.html"].append("Limitations I found")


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
        for label, ctx_args in (("desktop", {"viewport": {"width": 1366, "height": 900}}),
                                ("mobile", {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True, "device_scale_factor": 2})):
            ctx = browser.new_context(**ctx_args)
            for url, needles in PAGES.items():
                page = ctx.new_page()
                r = check(page, url, needles)
                name = url.replace("project.html?id=", "project-").replace(".html", "")
                page.screenshot(path=str(OUT / f"{label}-{name}.png"), full_page=True)
                ok = not r["console_errors"] and not r["broken_images"] and r["overflow_px"] <= 1 and not r["missing_text"]
                failures += 0 if ok else 1
                report[f"{label}:{url}"] = dict(r, ok=ok)
                print(f"{'OK  ' if ok else 'FAIL'} {label:7} {url:55} imgs={r['images']:2} overflow={r['overflow_px']}"
                      + (f" errors={r['console_errors'][:2]}" if r["console_errors"] else "")
                      + (f" broken={r['broken_images']}" if r["broken_images"] else "")
                      + (f" missing={r['missing_text']}" if r["missing_text"] else ""))
                page.close()
            if label == "mobile":  # mobile menu opens and links are reachable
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
    (OUT / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\n{len(report)} checks, {failures} failing. Report: {OUT / 'report.json'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
