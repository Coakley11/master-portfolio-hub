#!/usr/bin/env python3
"""Generate the portfolio resume PDF.

Default output is a CANDIDATE file under Resume/candidate/ so the public
daniel-cohen-resume.pdf is never overwritten by accident. Pass --publish to
write the public file (only after the candidate has been approved).

Employment dates are cross-checked against Portfolio Website/data/projects.json
so the PDF cannot drift from the website's factual employment history.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
JSON_PATH = HUB / "Portfolio Website" / "data" / "projects.json"
CANDIDATE = HUB / "Resume" / "candidate" / "daniel-cohen-resume-candidate.pdf"
PUBLIC = HUB / "Portfolio Website" / "assets" / "docs" / "daniel-cohen-resume.pdf"
FONT_DIR = Path("C:/Windows/Fonts")

NAVY = (30, 58, 95)
TEXT = (38, 50, 66)
MUTED = (88, 99, 115)
RULE = (170, 182, 198)

CONTACT = [
    "Queens, New York",
    "daniel.cohen11@yahoo.com",
    "linkedin.com/in/daniel-cohen-355319340",
    "github.com/Coakley11",
]
PORTFOLIO = "coakley11.github.io/master-portfolio-hub"

HEADLINE = "AI Quality Evaluation  •  Data Quality & Analytics  •  Product Management  •  Founder, Daniel AI Suite"

SUMMARY = (
    "Analytical professional with an M.A. in Statistics & Applied Mathematics, an MBA in Finance & Investments, and passed "
    "Society of Actuaries Exams P, FM, and MFE. More than a decade of paid college and K–12 mathematics and statistics "
    "teaching (grading and scoring against answer keys, accuracy review, written feedback, electronic records, and Excel), "
    "plus earlier bookkeeping and bank-reconciliation work. Founder and product owner of Daniel AI Suite, independent "
    "software products in data quality, AI evaluation, sports analytics, music education, finance, and robotics. Seeking "
    "remote, part-time work (about 15–20 hours/week) in AI quality evaluation, data quality assurance, spreadsheet QA, "
    "and data analysis."
)

# (title, org, period, [bullets]) — periods must match projects.json (checked below)
EXPERIENCE = [
    ("Independent Tutoring Business", "Self-employed", "Current", [
        "One-on-one instruction, adapting explanations to each student's questions and needs.",
    ]),
    ("Full-Time High School Mathematics Teacher", "The Montfort Academy, Mount Vernon, NY", "2024 — 2026", [
        "Taught Algebra II, Geometry, and Pre-Calculus; supported Chemistry and Physics laboratory sessions.",
        "Maintained electronic student records (grades, attendance, rosters, assignment completion) and corrected recorded information when needed.",
        "Created, administered, graded, and recorded exams, homework, quizzes, and written responses; reviewed work for mathematical accuracy, reasoning, and completeness.",
        "Tracked performance across marking periods, prepared progress information, and communicated professionally with parents.",
    ]),
    ("Permanent Full-Time Substitute Teacher", "Yeshiva Har Torah, Queens, NY", "2021 — 2024", [
        "Followed detailed teacher plans and school procedures across changing K–8 classrooms, subjects, and schedules.",
        "Often received unfamiliar assignments on short notice and independently determined how to deliver the lesson and maintain continuity; maintained and reviewed student work and classroom records.",
    ]),
    ("College Mathematics & Statistics Instructor", "Kingsborough CC · Queens College · Pace University · Yeshiva University", "2012 — 2020", [
        "Kingsborough Community College (CUNY), 2014–2019: Quantitative Reasoning and algebra courses. Queens College (CUNY): Business Statistics lab, 2012; Adjunct Lecturer in Probability & Statistics and Calculus, 2015–2019. Pace University and Yeshiva University, 2020: complete college courses taught remotely by Zoom.",
        "Independently prepared syllabi and materials, graded exams, homework, and multi-step quantitative solutions, identified where reasoning or calculations went wrong, and assigned partial credit.",
        "Used answer keys and established scoring procedures (including Scantron-based assessment at Kingsborough); entered and maintained results in electronic grading systems and spreadsheets and met grading and reporting deadlines.",
        "Used Excel and computer-lab instruction for formulas, sorting, charts, descriptive and inferential statistics, and financial applications; communicated with students by email about exams, assignments, and deadlines.",
    ]),
    ("College Assistant, Academic Tutor & Private Tutor", "Queens College (2011–2014); tutoring organizations and private clients", "2011 — 2024", [
        "Reviewed student work in mathematics, statistics, economics, finance, and SAT preparation; identified errors and gave targeted explanations and written feedback.",
    ]),
    ("Bookkeeping / Accounting Support", "Village Copier, New York, NY", "c. 2009 — 2010", [
        "Performed bookkeeping-related spreadsheet work and bank reconciliation, comparing printed and online bank records with electronic records and investigating discrepancies.",
        "Entered financial information, used Excel calculations (sums, averages), and corrected entries when amounts or records did not match; cross-checked source documents to find data-entry errors and duplicate items.",
    ]),
    ("Accounting / Financial Work", "CureMD", "c. 2007", [
        "Accounting and financial work, including Excel charts related to profit-and-loss information.",
    ]),
]

FOUNDER = ("Founder & Product Owner — Daniel AI Suite", "2024 — Present", "Independent software product development")
PROJECTS_INTRO = (
    "Define requirements, priorities and acceptance criteria; direct AI development agents; evaluate and verify "
    "AI-generated work; document defects and re-test fixes on desktop and mobile."
)
PROJECTS = [
    ("AI Data Quality Checker", "Python, pandas, Streamlit",
     "Spreadsheet QA: scans CSV/Excel files across nine categories (duplicates, missing, invalid, inconsistent, "
     "cross-column) with severity levels and plain-English explanations. AI evaluation: 22 rubric check types, a Model A "
     "vs B sign test, and a human review queue with exported decisions and notes. Defect investigation and verification: "
     "reproduced and documented 11 of the tool's own limitations, including a floating-point error that lets borderline "
     "scores skip human review, with severity ratings and acceptance criteria; verified the rule engine against reviewed "
     "regression fixtures."),
    ("Baseball Explorer", "Python, Streamlit, scikit-learn, Supabase",
     "Fantasy baseball decision support: explainable Decision Score draft engine, Random Forest projections with holdout "
     "error, significance-tested comparisons, live multiplayer draft rooms verified on desktop and phone, and a League "
     "Discussion Room in development."),
    ("AI Music Practice Coach", "Python, Streamlit, NumPy audio",
     "Practice studio with Key Cycling through all keys, concert/written/guitar-shape transposition, generated backing "
     "tracks, improvisation missions, and an instrument-aware AMI coach; musical-correctness QA with baseline-vs-candidate "
     "regression comparisons."),
    ("Investment Explorer, Robotics Lab and Command Center", "Python, Streamlit, MuJoCo, Supabase",
     "Portfolio health, efficient frontier, Monte Carlo and TWR/XIRR analysis; a simulation-first humanoid robotics lab "
     "with measurable mission criteria; and a suite hub with account-isolated activity tracking."),
]
ADDITIONAL = [
    ("SQL & Excel workbooks", "Excel, SQL",
     "Practice workbooks with PivotTables, KPI dashboards, and structured SQL queries across finance, insurance, credit "
     "risk, and sports data, including an AI-evaluation practice workbook (150-row dataset, prompt rating, pairwise "
     "comparison) — independent practice, not paid evaluation work."),
]

SKILLS = [
    ("Professional Skills",
     "Excel (formulas, sorting, charts, PivotTables, grade and bookkeeping records); grading and scoring against answer keys "
     "and criteria; electronic records; reports and written feedback; Word, Google Docs, Zoom, Google Meet; professional email."),
    ("Quantitative & Statistical Skills",
     "Probability, statistical inference, hypothesis testing, regression, simulation and financial mathematics, from graduate "
     "coursework, passed SOA Exams P, FM and MFE, and college-level teaching."),
    ("Technical & Product Development Skills",
     "Python (Pandas, NumPy, scikit-learn), SQL, Streamlit, Plotly, APIs, Git/GitHub, Supabase; Monte Carlo simulation and "
     "portfolio optimization; rubric-based AI response evaluation; data validation and spreadsheet QA; defect investigation; "
     "acceptance criteria, regression and browser testing; product management and AI-assisted development."),
]

EDUCATION = [
    ("M.A., Statistics & Applied Mathematics", "Hunter College", "GPA 3.93"),
    ("MBA, Finance & Investments", "Baruch College, Zicklin School of Business", "Overall GPA 3.88 · Finance GPA 4.00"),
    ("B.A., Mathematics & Economics", "Queens College, CUNY Honors College", "Magna Cum Laude"),
]
CREDENTIALS = (
    "Passed Society of Actuaries Exams P/1 (Probability), FM/2 (Financial Mathematics) and MFE (Models for Financial "
    "Economics), 2012–2013  •  Passed New York State teacher certification exams: Mathematics CST (004) and Educating All "
    "Students (EAS 201)  •  Arthur D. Gayer Memorial Award in Economics (Queens College)"
)


def ensure_fpdf() -> None:
    try:
        import fpdf  # noqa: F401
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "fpdf2", "-q"])


def check_against_site() -> list[str]:
    """Return mismatches between this PDF's employment periods and projects.json."""
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    site_periods = " | ".join(f"{e['organization']} {e['period']}" for e in data["resume"]["experience"])
    problems = []
    norm = lambda p: p.replace(" — ", "–").replace("—", "–").replace(" ", "")
    expect = {
        "Montfort": "2024–2026", "Har Torah": "2021–2024", "Village Copier": "c.2009–2010", "CureMD": "c.2007",
    }
    for name, period in expect.items():
        row = next((e for e in data["resume"]["experience"] if name in e["organization"]), None)
        if not row or norm(row["period"]) != period:
            problems.append(f"{name}: site period {row['period'] if row else None!r} != PDF {period}")
    if "Montfort" in site_periods and "Present" in next(e["period"] for e in data["resume"]["experience"] if "Montfort" in e["organization"]):
        problems.append("Montfort marked Present on site")
    return problems


def build(out: Path) -> None:
    from fpdf import FPDF

    pdf = FPDF(unit="mm", format="Letter")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_font("A", "", str(FONT_DIR / "arial.ttf"))
    pdf.add_font("A", "B", str(FONT_DIR / "arialbd.ttf"))
    pdf.add_font("A", "I", str(FONT_DIR / "ariali.ttf"))
    pdf.add_font("A", "BI", str(FONT_DIR / "arialbi.ttf"))
    pdf.set_margins(15, 13, 15)
    pdf.add_page()
    pdf.set_title("Daniel Cohen — Resume")
    pdf.set_author("Daniel Cohen")
    epw = pdf.epw
    SZ = 9.6

    def font(style="", size=SZ, color=TEXT):
        pdf.set_font("A", style, size)
        pdf.set_text_color(*color)

    def need(h: float) -> None:
        """Start a new page if h mm will not fit (avoids orphan headings/bullets)."""
        if pdf.get_y() + h > pdf.h - 14:
            pdf.add_page()

    def lines_for(text: str, w: float, h: float) -> float:
        n = len(pdf.multi_cell(w, h, text, dry_run=True, output="LINES"))
        return n * h

    def section(title: str) -> None:
        need(22)
        pdf.ln(2.6)
        font("B", 10, NAVY)
        pdf.cell(0, 5, title.upper(), new_x="LMARGIN", new_y="NEXT")
        pdf.set_draw_color(*RULE)
        pdf.set_line_width(0.25)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + epw, pdf.get_y())
        pdf.ln(1.6)

    def para(text: str, size=SZ, color=TEXT) -> None:
        font("", size, color)
        need(lines_for(text, epw, 4.2))
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(epw, 4.2, text, align="L", new_x="LMARGIN", new_y="NEXT")

    def bullet(text: str) -> None:
        font("", SZ - 0.2)
        need(lines_for(text, epw - 5, 4.4))
        y = pdf.get_y()
        pdf.set_x(pdf.l_margin + 1.5)
        pdf.cell(3, 4.4, "•")
        pdf.set_xy(pdf.l_margin + 5, y)
        pdf.multi_cell(epw - 5, 4.4, text, align="L", new_x="LMARGIN", new_y="NEXT")

    def head(left: str, right: str, sub: str | None = None) -> None:
        need(20)
        font("B", 9.6)
        pdf.cell(epw - 42, 4.6, left)
        font("", SZ, MUTED)
        pdf.cell(42, 4.6, right, align="R", new_x="LMARGIN", new_y="NEXT")
        if sub:
            font("I", SZ - 0.3, MUTED)
            pdf.cell(0, 4.4, sub, new_x="LMARGIN", new_y="NEXT")

    # Header
    font("B", 20, NAVY)
    pdf.cell(0, 9, "DANIEL COHEN", align="C", new_x="LMARGIN", new_y="NEXT")
    font("B", 9.6, TEXT)
    pdf.cell(0, 5, HEADLINE, align="C", new_x="LMARGIN", new_y="NEXT")
    def centered_links(parts, size=8.6, sep="  |  "):
        """One centred line of text segments; segments with a URL are clickable links."""
        font("", size, MUTED)
        total = sum(pdf.get_string_width(t) for t, _ in parts) + pdf.get_string_width(sep) * (len(parts) - 1)
        pdf.set_x((pdf.w - total) / 2)
        for i, (t, url) in enumerate(parts):
            if i and sep:  # note: cell(0) would stretch to the right margin
                font("", size, MUTED)
                pdf.cell(pdf.get_string_width(sep), 4.2, sep)
            font("", size, NAVY if url else MUTED)
            pdf.cell(pdf.get_string_width(t), 4.2, t, link=url or "")
        pdf.ln(4.2)

    def link_for(item: str) -> str:
        if "@" in item:
            return f"mailto:{item}"
        if item.startswith(("linkedin.com", "github.com")) or "." in item.split("/")[0] and "/" in item:
            return f"https://{item if not item.startswith('linkedin') else 'www.' + item}"
        return ""

    centered_links([(c, link_for(c)) for c in CONTACT])
    centered_links([("Portfolio: ", ""), (PORTFOLIO, f"https://{PORTFOLIO}/")], sep="")

    def project(name: str, tech: str, desc: str) -> None:
        font("", SZ - 0.2)
        need(4.2 + lines_for(desc, epw - 1.5, 4.4))  # keep each project's title with its text
        font("B", 9.2)
        pdf.set_x(pdf.l_margin)
        pdf.cell(pdf.get_string_width(name) + 2, 4.2, name)
        font("I", 8.4, MUTED)
        pdf.cell(0, 4.2, tech, new_x="LMARGIN", new_y="NEXT")
        font("", SZ - 0.2)
        pdf.set_x(pdf.l_margin + 1.5)
        pdf.multi_cell(epw - 1.5, 4.4, desc, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(0.9)

    section("Professional Summary")
    para(SUMMARY)

    section("Independent Software Product Development")
    head(FOUNDER[0], FOUNDER[1], FOUNDER[2])
    para(PROJECTS_INTRO, SZ - 0.2, TEXT)
    pdf.ln(0.8)
    for name, tech, desc in PROJECTS:
        project(name, tech, desc)

    section("Education & Credentials")
    for deg, school, detail in EDUCATION:
        font("B", 9.4)
        dw = pdf.get_string_width(deg) + 2
        pdf.cell(dw, 4.4, deg)
        font("", SZ - 0.1, MUTED)
        pdf.cell(epw - dw - 52, 4.4, f"— {school}")
        pdf.cell(52, 4.4, detail, align="R", new_x="LMARGIN", new_y="NEXT")
    font("", SZ - 0.4, MUTED)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(epw, 4, CREDENTIALS, new_x="LMARGIN", new_y="NEXT")


    LW = 46  # label column; long labels wrap onto two lines instead of overlapping the text
    font("", SZ - 0.2)
    skills_h = sum(lines_for(t, epw - LW, 4.4) + 0.8 for _, t in SKILLS)
    need(skills_h + 9.5)  # keep the whole Skills block with its heading (2.6 + 5 + 1.6 mm) on one page
    section("Skills")
    for label, text in SKILLS:
        font("", SZ - 0.2)
        h_text = lines_for(text, epw - LW, 4.4)
        font("B", SZ - 0.2)
        need(max(h_text, lines_for(label, LW - 3, 4.4)))
        y = pdf.get_y()
        pdf.set_xy(pdf.l_margin, y)
        pdf.multi_cell(LW - 3, 4.4, label, align="L", new_x="LMARGIN", new_y="NEXT")
        y_label = pdf.get_y()
        pdf.set_xy(pdf.l_margin + LW, y)
        font("", SZ - 0.2)
        pdf.multi_cell(epw - LW, 4.4, text, align="L", new_x="LMARGIN", new_y="NEXT")
        pdf.set_y(max(y_label, pdf.get_y()))
        pdf.ln(0.8)

    section("Professional Experience")
    for title, org, period, bullets in EXPERIENCE:
        font("", SZ - 0.2)
        need(4.6 + 4.4 + sum(lines_for(b, epw - 5, 4.4) for b in bullets))  # keep each entry on one page
        head(title, period, org)
        for b in bullets:
            bullet(b)
        pdf.ln(1.1)

    section("Additional Projects")
    for name, tech, desc in ADDITIONAL:
        project(name, tech, desc)

    out.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(out))
    print(f"Wrote {out}  ({pdf.page_no()} pages)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", action="store_true", help="write the public daniel-cohen-resume.pdf (after approval)")
    args = ap.parse_args()
    ensure_fpdf()
    problems = check_against_site()
    if problems:
        print("Employment history mismatch with projects.json:")
        for p in problems:
            print(" -", p)
        return 1
    build(PUBLIC if args.publish else CANDIDATE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
