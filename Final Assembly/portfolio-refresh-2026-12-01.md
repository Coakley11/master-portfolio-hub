# Portfolio Refresh — December 1, 2026

Branch `portfolio/refresh-2026-12-01` (worktree `Analytics_Portfolio/portfolio-refresh-wt`). **Not pushed, merged or deployed.** Production (`master`) is unchanged.

## 1. Positioning

| Item | Before (Oct 2026) | Now |
|---|---|---|
| Headline | Quantitative Analytics, AI & Data | **AI Quality Evaluation · Data Quality & Analytics · Product Management · Founder of Daniel AI Suite** |
| Availability | "remote part-time, contract, project-based" | **Remote, part-time, about 15–20 hours/week**: a banner in the first viewport, plus the contact page, résumé pages and social card |
| Roles | 5 generic "areas of work" | 4 prioritised clusters, each with evidence: AI Evaluation & AI QA (primary) · Data Quality & Validation · Excel & Spreadsheet QA · Data, Statistical & Research Analysis |
| Founder / PM work | Banned by `validate-positioning.py` | Dedicated section: product ownership, design and architecture, directing AI agents, quality and release. States plainly that the code is AI-assisted, not hand-written, and that no paid subscriptions are live |
| Employment history | Factual | **Unchanged.** Daniel AI Suite stays listed separately as independent project work |

No salary is published anywhere. The validator now bans salary-expectation wording.

## 2. New and changed pages

- `evaluation.html`: AI Evaluation & Data Quality. Case Study A (spreadsheet data quality) and Case Study B (rubric-based AI response evaluation), plus a role-duty-to-evidence map and scope limits. Every table comes from the Data Quality Checker's own engine (`scripts/build-dqc-case-studies.py`, checker commit `7bcc444`, 2026-11-29), run on synthetic sample files bundled with that repo. Both case studies carry a "Portfolio demonstration" notice.
- `qa.html`: QA & Verification. A seven-step process, capabilities, test results quoted with date and context, and real defect examples for Baseball, Music, Data Quality Checker, Robotics and suite security. Each example cites its commit or document.
- `index.html`: rebuilt for recruiters in this order: hero and availability → roles sought → at a glance → Data Quality Checker spotlight → QA → Daniel AI Suite with a status legend → founder role → skills and education → résumé and contact.
- `project.html`: capabilities grouped by verification status, captions with status badges on screenshots, my role and key decisions, QA examples, transferable skills, known limitations, and a verification-evidence sidebar.
- All pages: new navigation (with a mobile menu), skip link, footer links, favicon and suite branding. Open Graph and Twitter metadata on the main pages, and a social card (`assets/social-card.png`).

Status vocabulary, used consistently: **Live · verified**, **In development build**, **Awaiting verification**, **Prototype**, **Planned**.

## 3. Applications reviewed

| App | Repo state reviewed | Headline status on the portfolio |
|---|---|---|
| AI Data Quality Checker | private, `dev` @ 7bcc444 (Nov 29) | In development · not yet hosted |
| Baseball Explorer | `dev` @ b6c47ed (Dec 1); `qa/multiplayer-only-20261130`, `qa/integration-20261130` | Live (deploys from `dev`) · active development |
| AI Music Practice Coach | `origin/dev` @ 06142cd1 (Nov 30); `main` = July 30 features + security patches | In active development (the public link is the dev deployment) |
| Robotics Lab | private, feature-branch chain to a9f39dd (Nov 29), paused | Simulation prototype · paused |
| Investment Explorer | `dev` (deployed) | Live · stable (selective refresh) |
| AI Command Center | `main` = May 2026; `dev` 215 commits ahead | Live (May build) · updates in development |
| Applied Math (AMI), Basketball, Future Lens | security and branding only since Oct | Unchanged content; status labels added |

## 4. Significant work found that the previous portfolio did not show

- **Baseball:**
  - League Discussion Room: chat, DMs, commissioner announcements, standings, rosters, trades, and a rules workflow that updates league settings. On a branch; 18/21 multi-account checks.
  - Baseball AMI draft coach A1–A6, merged Dec 1.
  - Live Draft stabilisation, verified on desktop and phone.
  - Simulated Next Pick rebuild.
  - Weighted rate categories.
  - Waiver Wire planned moves.
  - ML projections that report their holdout error.
  - Mobile M1–M7.
  - Next.js web prototype.
- **Music:**
  - Key Cycling: semitones, whole tones and circle of fourths, ascending or descending, with concert, written and guitar-shape modes.
  - Live Follow-Along lead sheet.
  - Practice Melody.
  - The AMI music coach: exercises with notation, fingering diagrams, sax technique, bass TAB, and honest declines.
  - 17 mission types.
  - Karaoke sets.
  - Experimental recorded instrument layers.
  - Billing rehearsal (staging only).
  - 122 curated songs.
- **Data Quality Checker:** the whole application is new to the portfolio. It includes nine scan categories, a rule engine, 22 evaluation check types, a review queue, cleaning, reconciliation and modeling.
- **Robotics Lab:** the whole project is new to the portfolio. It includes the MuJoCo humanoid (11 joints, 22 sensors), missions, cameras, the Virtual Human Lab and a safety gate.
- **Suite:**
  - Account-isolation and identity fixes.
  - Session restoration from shared links removed.
  - An eight-app directory and meaningful-activity tracking in the Command Center.
  - The approved logo system.

## 5. Screenshots and their provenance

All screenshots live in `Portfolio Website/assets/screenshots/`, with copies archived in `Screenshots/*/2026-12-refresh/`.

| Set | Source | Notes |
|---|---|---|
| Baseball 01–06 | **Fresh capture, Dec 1**: `git archive origin/dev`, run locally in credential-free local mode (no sign-in, no cloud), normal visitor UI | Draft Assistant, ML projections, Compare Players, trend statistics, Draft Lab, Leaderboards |
| Baseball 07 | QA evidence from the Nov 29 signed-in verification run (local evidence folder) | Phone, Shared draft lobby; synthetic QA accounts only |
| Baseball 08–10 | QA evidence, Nov 30 – Dec 1 (`ami6-2`, `mp3-9`), cropped to the main panel | AMI coach; League Discussion Room and trades. Badged "Development preview · awaiting verification"; captions note the QA test session |
| Music 01–05 | **Fresh capture, Dec 1**: `git archive origin/dev` @ 06142cd1, run locally in open-access mode with an isolated data directory | Song card, Key Cycling (circle of fourths), written-key cycling for alto sax, AMI guide-tone exercise with notation, AMI declining a request it can't spell correctly |
| Music 06–07 | Existing July 2026 production captures | Composition Studio, Multitrack; captions dated |
| Data Quality 01–04 | The portfolio's own `evaluation.html` tables, which hold the engine's real output | Badged "Portfolio demonstration · synthetic data"; not app screenshots |
| Robotics 01–03 | Offscreen renders from the lab's own MuJoCo model and camera definitions (`Simulation.render`), with missions run through physics (`run_mission`) | Badged "Simulation render · no physical robot" |
| Investment, Command Center, AMI, Basketball, Future Lens | Existing July 2026 captures, reviewed | Command Center `workspace-account.png` **removed** (it showed a sign-in email). Investment shots use preset sample portfolios; no personal-ledger pages |

Key Cycling labels were read from the rendered UI, not assumed:

- "🔄 Key Cycling: On / Off"
- Interval: "Semitones / Whole tones / Circle of Fourths"
- Direction: "Ascending / Descending"
- Key Spelling options
- The console shows CURRENT KEY, NEXT KEY, "1 / 12", "SOUNDING KEY … Concert pitch you hear", "WRITTEN", and the Previous Key, Pause, Next Key and Stop Key Cycling controls

There is no separate circle-of-fifths option; the copy says descending fourths gives the circle of fifths. Instrument options were read from the UI as well: Piano, Guitar, Bass, Saxophone (with type), Flute, Trumpet, Clarinet, Voice, Other.

AMI's guide-tone exercise was checked musically. The B♭ chord's 3rd and 7th are D and A, written for alto saxophone as B and F♯, and that matches the output.

## 6. Verification

- `scripts/validate-positioning.py`: **OK**. Checks headline parts, availability (remote, part-time, 15–20), negation-aware over-claim bans, factual employment, private-repo link hygiene, status keys and screenshot existence.
- `scripts/check-links.py`: **OK**, 74 internal references resolve.
- `scripts/verify-site-browser.py`: **37/37 OK**, covering 18 pages × desktop (1366 px) and mobile (390 px), plus the mobile menu. Checks for console errors, broken images, horizontal overflow, text clipped past the viewport, rendering artifacts (`[object Object]`, `undefined`, `NaN`) and required content. Report and reduced captures are in `verification/2026-12-01/`.
- Visual review caught and fixed:
  - a case-study sentence printing `[object Object]` (a check list rendered instead of its count of 33);
  - mobile text clipped by a wide table (a CSS grid `min-width` issue);
  - a double-escaped ampersand;
  - uppercase captions;
  - orphaned grid cards;
  - a stacked mobile header;
  - a badge covering a figure title.
- Candidate résumé: 22 key facts cross-checked against the site, all consistent, with no stale claims.
- Shared-machine rules:
  - Waited for the Music AMI `CLAUDE_HEAVY_JOB` lock to clear.
  - Claimed the lock with the 2-second Codex re-check, ran one app server at a time on port 8728, and released the lock afterwards.
  - Free RAM stayed between 4.0 and 6.0 GB.
  - Only my own server processes were stopped (PIDs checked by command line).
- No application repository was modified. App trees were exported with `git archive`, and the Data Quality Checker was cloned read-only into a scratch directory.

## 7. Intentionally omitted or not verifiable

- Data Quality Checker and Robotics **interface** screenshots: both apps require a real account sign-in with no demo bypass. Bypassing it would weaken authentication, so I didn't. A signed-in capture session is needed.
- Baseball portfolio Screenshot/Demo Mode toggles: admin-only (Developer Mode), so not used.
- Baseball: in-room trade acceptance, three-seat Shared drafts and a natural 60-second timer expiry are unverified upstream and are described as such. Waiver Wire planned moves and Simulated Next Pick are described as "awaiting merge" only; I couldn't capture them because they're branch-only.
- Music: the live lead-sheet follow-along needs audio playback, so it wasn't captured. Composition and Multitrack show July captures.
- Investment personal-ledger pages (real brokerage data) and any signed-in Command Center view: deliberately not shown.
- Tutoring website (live Stripe checkout): outside this brief and left out.

## 8. Outstanding issues and decisions for the owner

1. **Public résumé PDF unchanged, as instructed.** It still says "Open to remote part-time, contract, and project-based analytical work" and uses the October headline. The candidate is at `Resume/candidate/daniel-cohen-resume-candidate.pdf`. After approval, run `python scripts/generate-resume-pdf.py --publish`.
2. **Command Center "Open app" goes to the May 2026 production build**, labelled as such. Merge CC `dev` → `main` (an application decision) or approve linking its dev deployment.
3. **Defects found in the apps while preparing this refresh (not fixed; out of scope).** They are now formally tracked in `QA Trackers/dqc-defect-tracker.md`: ten items (DQC-001–010), each with expected and actual behaviour, a reproducible example, root cause, severity, proposed improvement and acceptance criteria. All ten reproduce under `scripts/dqc-defect-repro.py`. The tracker adds DQC-010, an antonym spelling suggestion ("inactive" → "Active"). The site summarises the backlog on the Data Quality Checker page and the evaluation page. Original notes:
   - **Data Quality Checker** `src/evaluation.py` `score_response`: a score exactly at threshold + band (0.85 with threshold 0.80 and band 0.05) goes to review because `0.85 − 0.80` evaluates to `0.04999…` in floating point, although the comparison is a strict `<`.
   - **Data Quality Checker** default settings: when an answer-key column is mapped, the evaluation seed adds a global `exact_match`, which fails correct multiple-choice and free-text answers (this is the subject of Case Study B).
   - **Data Quality Checker** automatic scan misses with defaults: domain typos (`gmial.com`), a `mailto:` prefix, 9-digit phone numbers, misspelled categories, and every numeric check on a currency column that was profiled as text.
   - **Music:** `README` test counts and catalog figures are stale. The research summary's "about 80 songs" was wrong: the catalog has 122 curated songs.
4. **Benchmark: removed from the site pending confirmation.** The methodology is documented and the result reproduces: 26 of 26 planted conditions detected, 31 findings, 83.9% of findings matching the key. But the provenance and permitted use of the 100-record file can't be verified from the repository. The site now cites the repo-authored regression fixture instead (18 expected findings reproduced; 0 on the clean file). Prepared wording for the benchmark is in `publication-checklist-2026-12.md`.
5. AMI's real-browser QA round (Dec 1) is on a branch; the Music AMI images come from `dev`.

## 8a. Final review pass (Dec 1, second checkpoint)

- **"How it's built" sections** added for Baseball, Music, Data Quality Checker and Robotics: data layers, state ownership, deterministic AI design, persistence, safety interfaces and verification approach.
- **Founder-to-roles bridge** added on the homepage. Founder work is presented as the evidence base for the evaluation and QA roles, and is explicitly not employment.
- **Candidate résumé**: one factual addition (the documented limitations, now 11). Re-audited, with no customer, revenue, adoption or employment claims.
- **New documents:** `QA Trackers/dqc-defect-tracker.md`, `Final Assembly/screenshot-capture-plan-2026-12.md`, `Final Assembly/publication-checklist-2026-12.md`.

## 8b. Final refinements before publication (Dec 1, third checkpoint)

- **Wording:** defensive or repeated phrasing removed (for example "I don't claim…", repeated "not employment"). Transparency about AI-assisted development, product maturity and billing is kept, stated positively.
- **Contrast:** WCAG AA across 20 pages at desktop and mobile. Text accent `#60a5fa`, solid fills `#2563eb`; no layout change. 0 failures.
- **Music Style Jam:** listed as *Awaiting verification*, with the open groove and tempo issue stated, and not described as verified.
- **Security wording:** examples are described by outcome only (account isolation verified, save results reported truthfully, stronger identity checks, session handling hardened).
- **Screenshot privacy audit:** four images with a sign-in email or workspace profile were removed from the site and the archive, 11 older images were cropped and two blurred. See the publication checklist, section B, including the note that the removed images are already in production and the repository history.
- **Résumé v5 approved:** "a floating-point error affecting review-boundary classification", plus the same wording on the site. Published to the branch's `assets/docs/daniel-cohen-resume.pdf`. Site and résumé both cite 11 limitations; DQC-011 is shown on the site as a Low, fail-safe message issue.
- **Rollback point:** local tag `portfolio-prod-pre-refresh-2026-12` at `6b37966`.

## 9. Reviewing and deploying

```powershell
cd "Portfolio Website"   # from the worktree root
python -m http.server 9890 --bind 127.0.0.1   # then open http://127.0.0.1:9890/
```

Re-run the checks from the worktree root:

```powershell
python scripts/validate-positioning.py; python scripts/check-links.py; python scripts/verify-site-browser.py
```

Deployment happens only after approval. Merge `portfolio/refresh-2026-12-01` into `master`; the existing GitHub Actions workflow publishes `Portfolio Website/` on every push to `master`.
