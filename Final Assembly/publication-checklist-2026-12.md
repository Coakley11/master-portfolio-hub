# Publication checklist: portfolio refresh

Everything stays local on `portfolio/refresh-2026-12-01` until the owner explicitly approves publication. Pushing to `master` deploys automatically, so the merge **is** the publication step.

## A. Owner decisions (blocking)

- [ ] **Content review.** Read through these pages locally (http://127.0.0.1:9890/):
  - `index.html`
  - `evaluation.html`
  - `qa.html`
  - all nine `project.html?id=…` pages
  - `career-profile.html`, `executive-summary.html`, `resume-preview.html`, `contact.html`
- [ ] **Positioning.** Confirm the headline *AI Quality Evaluation · Data Quality & Analytics · Product Management · Founder of Daniel AI Suite*, plus the line "remote, part-time, about 15–20 hours/week".
- [ ] **Résumé approval.** Review `Resume/candidate/daniel-cohen-resume-candidate.pdf`. If it's approved:
  - run `python scripts/generate-resume-pdf.py --publish`;
  - confirm that `Portfolio Website/assets/docs/daniel-cohen-resume.pdf` changed and that its headline matches the site;
  - commit.

  Until it's approved, the downloadable PDF still says "Open to remote part-time, contract, and project-based analytical work", which differs slightly from the site.
- [ ] **Benchmark (optional to include).** The 100-record benchmark reproduces (26/26 planted conditions; 31 findings; 26 of 31 findings match the answer key). Its **provenance and permitted use are unverified**: the repository says only that the files were "copied unchanged from Downloads at the user's request". It is currently **excluded** from the site.
  - If you confirm you created the file or are free to cite it, and that it is not recruitment or employer assessment material, add this wording to the Data Quality Checker page:

    > *On a 100-record fictional order file with an answer key of 26 planted conditions, the automatic scan flagged all 26 (31 findings in total; 26 match the key). This measures coverage of those planted conditions only. The file contains no spelling or phone cases, and ten known gaps are tracked separately, so it is not a general accuracy rate.*
- [ ] **Command Center link.** Keep the current labelled link to the May 2026 production build (the default). Don't merge or deploy the Command Center just for the portfolio.

## B. Outstanding screenshots (non-blocking, but recommended before sharing widely)

See `screenshot-capture-plan-2026-12.md` for exact pages, file names and labels.

- [x] AI Data Quality Checker interface: **10 shots captured Dec 1, 2026** in a signed-in local session (Local-Only mode, synthetic samples, account sidebar cropped). Sign-in needed Option A config (DQC-011).
- [x] Robotics Lab interface: **9 shots captured Dec 1, 2026** in a signed-in local session (checkpoint a9f39dd, account sidebar cropped). Labelled simulation, prototype or planned; offscreen renders archived.
- [x] Music lead sheet during backing-track playback: **captured Dec 1, 2026** (`Music/08-lead-sheet-follow.png`, two moments 6 s apart, labelled Development preview).
- [ ] Optional, once merged upstream:
  - Baseball League Discussion Room from `dev` (replacing the QA-session crops);
  - Waiver Wire planned moves;
  - Simulated Next Pick.
- [ ] Optional: refresh the July 2026 captures (Investment, Command Center, Music Composition and Multitrack, Applied Math, Basketball, Future Lens) to the November suite branding. Use preset or demo data only, never personal-ledger pages.

## C. Factual re-verification at publication time

Development moves daily, so re-check these statuses on the day of publication and update labels if they've changed:

- [ ] **Baseball:** has the AMI A1–A6 hosted check passed? If so, change "Awaiting verification" to "Live". Is the League Discussion Room merged to `dev`?
- [ ] **Music:** has `dev` been merged to `main`? If so, the "In active development" and "Development preview" labels can move to "Live".
- [ ] **Data Quality Checker:** has the hosted deployment launched? Have any tracker items been fixed? (`python scripts/dqc-defect-repro.py <clone>` prints FIXED for those.)
- [ ] **Robotics:** is development still paused? Is anything deployed?
- [ ] **Billing:** still staging and sandbox only across the suite. The site says so; update it only if live billing is explicitly approved and launched.
- [ ] Test counts quoted on the QA page still carry their dates.

## D. Automated checks (run from the worktree root, with the site served on port 9890)

- [ ] `python scripts/validate-positioning.py`: expect **OK** (headline, availability, over-claim bans, factual employment, screenshot existence, no links to private repos).
- [ ] `python scripts/check-links.py`: expect **OK**.
- [ ] `python scripts/verify-site-browser.py`: expect **37/37** (desktop and mobile; console errors, broken images, overflow and clipped text, rendering artifacts, required content, mobile menu).
- [ ] `python scripts/dqc-defect-repro.py <clone>`: confirms the tracker still matches the app.
- [ ] Visual spot-check on a real phone after deployment.

## E. Security and privacy

- [ ] Scan the diff for keys, tokens, Supabase or Stripe identifiers, private or staging URLs and personal emails. The only email on the site is the public contact address; the sample data uses invented addresses.
- [ ] No screenshot shows a signed-in email, account ID, personal-ledger data or a development URL.
- [ ] Private repositories (Data Quality Checker, Robotics) show no GitHub links.

## F. Deployment (only after explicit approval)

1. From the main checkout: `git checkout master` and `git merge --ff-only portfolio/refresh-2026-12-01`. A fast-forward is possible because `master` hasn't moved since `6b37966`.
2. Run `git push origin master`. GitHub Actions ("Deploy Portfolio Website") publishes `Portfolio Website/`.
3. Watch the Actions run, then open https://coakley11.github.io/master-portfolio-hub/ and check the homepage, `evaluation.html`, `qa.html`, one project page, the résumé download and the contact email link.
4. Check the social preview card, for example with LinkedIn's Post Inspector.
5. **Rollback:** `git revert` the merge range on `master` and push, or re-run the workflow on the previous commit.

## G. After publication

- [ ] Update the LinkedIn headline and featured links to match the new positioning.
- [ ] Share the Data Quality Checker defect tracker with the checker's development workflow; it stays separate from the portfolio.
