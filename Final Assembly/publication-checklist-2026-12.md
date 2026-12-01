# Publication checklist: portfolio refresh

Everything stays local on `portfolio/refresh-2026-12-01` until the owner explicitly approves publication. Pushing to `master` deploys automatically, so the merge **is** the publication step.

Last full check: **December 1, 2026** (results below). Production is `master` = `origin/master` = `6b37966`, tagged locally as `portfolio-prod-pre-refresh-2026-12`.

## A. Owner decisions

- [ ] **Content review.** Read through these pages locally (http://127.0.0.1:9890/):
  - `index.html`
  - `evaluation.html`
  - `qa.html`
  - all nine `project.html?id=…` pages
  - `career-profile.html`, `executive-summary.html`, `resume-preview.html`, `contact.html`
- [ ] **Positioning.** Confirm the headline *AI Quality Evaluation · Data Quality & Analytics · Product Management · Founder of Daniel AI Suite*, plus the line "remote, part-time, about 15–20 hours/week".
- [x] **Résumé.** Approved; the final wording change ("a floating-point error affecting review-boundary classification") was applied in v5. `generate-resume-pdf.py --publish` has written it to `Portfolio Website/assets/docs/daniel-cohen-resume.pdf` **on this branch only**. Its text is identical to the candidate, it is 2 pages, and its 4 links work. The archive keeps v1–v5.
- [x] **Benchmark.** The 100-record "26/26" result stays **excluded**. The validator blocks 26/26 and "100% detection" claims.
- [x] **Command Center link.** It stays on the labelled May 2026 production build (`main` = `16dbb18`, May 31). Nothing was merged or deployed.

## B. Screenshots

- [x] AI Data Quality Checker: 10 shots, captured Dec 1, 2026 in a signed-in local session (Local-Only mode, synthetic samples, account sidebar cropped).
- [x] Robotics Lab: 9 shots, captured Dec 1, 2026 (checkpoint `a9f39dd`, account sidebar cropped). Labelled simulation, prototype or planned.
- [x] Music lead sheet during playback: `Music/08-lead-sheet-follow.png`, labelled Development preview.
- [x] **Privacy audit (Dec 1, 2026), every image under `Portfolio Website/assets/screenshots/` and the `Screenshots/` archive:**
  - Removed from the site and the archive:
    - `Command-Center/workspace-account.png` (showed the sign-in email);
    - `Command-Center/resume-music.png` and `Applied-Math/05-command-center.png` (workspace-profile sidebar);
    - archive `Baseball/04-shared-league-claims.png` (sign-in email and account handles).
    None was displayed on the refreshed pages; they were reachable only by direct URL. The manifests were updated.
  - Sidebars cropped from 11 older images (Applied Math, Future Lens, Investment, Basketball). Profile name blurred in Command Center `homepage-continue.png` and Basketball `01-home-dashboard.png`. The cleaned versions replace the archive originals.
  - **Already public before this branch:** the four removed images are on the live site (`6b37966`) and in this public repository's history. Publishing removes them from the site; they remain in git history unless the history is rewritten, which is a separate owner decision. The email shown is the same public contact address printed on the résumé.
- [ ] Optional, once merged upstream: Baseball League Discussion Room from `dev`; Waiver Wire planned moves; Simulated Next Pick.
- [ ] Optional: refresh the July 2026 captures to the November suite branding (preset or demo data only).

## C. Status verification (read-only, Dec 1, 2026)

| App | Branch evidence | Site label | Result |
|---|---|---|---|
| Baseball | `dev` `b6c47ed` merged AMI A3–A6 on Dec 1; production deploys from `dev` | AMI coach: "Merged Dec 1, 2026, awaiting the hosted check" | Accurate. Move it to Live once the hosted check passes |
| Music | `dev` is 2,552 commits ahead of `main`; `main` = July feature set + Nov 23–24 security commits | "In active development"; dev features labelled Development preview | Accurate |
| Music: Style Jam | Open groove/tempo issue (Jazz Swing, Latin Jazz or Blues can produce Ballad; BPM can change) | "Awaiting verification", with the issue stated | Accurate. It was misplaced under Baseball during this round and has been moved back to Music |
| Data Quality Checker | Private; `dev` = `7bcc444`; not hosted | "In development · not yet hosted"; 11 tracked limitations | Accurate. Site and résumé both say 11 |
| Robotics | Private; latest checkpoint `a9f39dd` (Nov 29); nothing deployed; no hardware | "Simulation prototype · paused" | Accurate |
| Command Center | `main` = May 31 build | "Live (May build) · updates in development" | Accurate |
| Investment, Applied Math, Basketball, Future Lens | `main` unchanged since the labels were written | Live / Prototype as labelled | Accurate |
| Billing | Staging and sandbox only | "Built and tested in staging and sandbox; not yet offered" | Accurate |

All seven public app links answered HTTP 200 (after Streamlit's sign-in redirect) on Dec 1. Re-check this table on the day of publication.

## D. Automated checks (Dec 1, 2026)

- [x] `validate-positioning.py`: **OK**.
- [x] `check-links.py`: **OK** (91 internal references).
- [x] `verify-site-browser.py`: **37/37** at desktop (1366) and mobile (390), including the mobile menu. The QA page's expected heading was updated to "Account isolation verified" after the security-wording change.
- [x] Contrast audit (WCAG AA, every text element on 20 pages at both widths): **0 failures**.
  - The accent used as text is now `#60a5fa` (4.3:1 → 6.4:1 on cards).
  - Solid buttons, the nav Résumé pill, the skip link and step numbers use `#2563eb` behind white text (3.7:1 → 5.2:1).
  - Difficulty tags were lightened.
  - There is no layout change. Text over gradients is measured against the underlying colour.
- [ ] Visual spot-check on a real phone after deployment.

## E. Security and privacy

- [x] No keys, tokens, Supabase or Stripe identifiers, or private or staging URLs in the diff. Security examples are described by outcome only, with no implementation detail and no unresolved vulnerabilities.
- [x] No displayed screenshot shows a signed-in email, account ID, profile name, personal-ledger data or a development URL (see B).
- [x] Private repositories (Data Quality Checker, Robotics) show no GitHub links.

## F. Deployment scope

- The only workflow, `.github/workflows/deploy-portfolio.yml`, runs on a push to `master` and uploads only `Portfolio Website/` to GitHub Pages. This branch does not change `.github/`.
- Publishing changes only this repository's Pages site. It does not deploy, merge or modify the Baseball, Music, Data Quality Checker, Robotics, Investment, Command Center, Applied Math, Basketball or Future Lens apps, which live in separate repositories with their own Streamlit deployments.

## G. Publication steps (only after explicit approval)

1. From the main checkout: `git checkout master`, then `git merge --ff-only portfolio/refresh-2026-12-01`. A fast-forward works while `master` stays at `6b37966`.
2. Run `git push origin master`. The "Deploy Portfolio Website" action publishes `Portfolio Website/`.
3. Watch the run, then open https://coakley11.github.io/master-portfolio-hub/ and check the homepage, `evaluation.html`, `qa.html`, one project page, the résumé download and the contact link.
4. Check the social preview card (for example with LinkedIn's Post Inspector).

## H. Rollback

The previous production version is commit `6b37966`, tagged locally as `portfolio-prod-pre-refresh-2026-12`. Optionally push the tag first: `git push origin portfolio-prod-pre-refresh-2026-12`.

- **Preferred (keeps history):**
  1. `git checkout master`
  2. `git revert --no-edit 6b37966..HEAD`, or `git revert -m 1 <merge>` if a merge commit was used.
  3. `git push origin master`

  The workflow redeploys the previous site.
- **Fast:** in GitHub Actions, re-run "Deploy Portfolio Website" for the run built from `6b37966`. Pages then serves the old build until the next push.

## I. After publication

- [ ] Update the LinkedIn headline and featured links to match the new positioning.
- [ ] Share the Data Quality Checker defect tracker with the checker's development workflow; it stays separate from the portfolio.
