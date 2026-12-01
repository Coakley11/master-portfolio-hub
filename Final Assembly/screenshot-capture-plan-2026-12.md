# Screenshot capture plan: signed-in apps and Music lead sheet

The AI Data Quality Checker and the Robotics Lab both require a real Daniel AI Suite sign-in and have no demo mode. Their interfaces have not been captured yet, and the portfolio currently shows engine-output tables (Data Quality Checker) and offscreen simulation renders (Robotics) instead. The plan also covers the Music lead sheet during playback.

## Two ways to capture

**Option A: you capture.** Use Chrome or Edge at 100% zoom, with the window about 1440 × 1000. Save the PNGs into `Screenshots/_incoming/<app>/`, using the file names below. I'll then crop, check privacy, optimise, caption and label them.

**Option B: assisted (recommended).**
1. I open a visible browser window on your machine with a fresh, temporary profile.
2. You type your sign-in yourself; I never see or store your credentials.
3. I drive the pages listed below and capture them.
4. The temporary profile is deleted afterwards.

This runs under the shared `C:\tmp\CLAUDE_HEAVY_JOB` lock, one app at a time, on port 8728, and only when Music AMI isn't using the lock and at least 4.5 GB of RAM is free.

## Privacy rules for every capture

- Keep **Account & Workspace** collapsed. Don't capture the *Account / Workspace* or *Command Center* pages; the latter shows a development URL.
- Use the synthetic samples named below only, never real files.
- In the Data Quality Checker, keep **Local-Only Processing Mode on**. That hides the cloud *Companies / Saved Documents / Reports* pages, which are private.
- Don't select the **"100-record order benchmark"** sample until its provenance is confirmed (see the publication checklist).
- If an email or account name appears anywhere, retake the shot; I'll also crop the sidebar.

## AI Data Quality Checker (8–10 shots)

Run it locally from its `dev` branch:

```
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8728
```

| # | File name | Page → steps | What must be visible | Label |
|---|---|---|---|---|
| 1 | `dqc-01-scan-findings.png` | **New Scan** → Data source *Fictional order sample* → **Run Automatic Scan** | Summary counts and the findings table with severity colours | In development |
| 2 | `dqc-02-finding-detail.png` | Same results → **View Original Record** on one finding | The explanation, suggested action and source row | In development |
| 3 | `dqc-03-rules.png` | New Scan → **Settings editor** (guided builder) with the saved order rules | Required, unique, allowed-values, range and cross-column rules | In development |
| 4 | `dqc-04-cleaning.png` | **Data Cleaning** → *Messy customer records (synthetic)* | Safe vs needs-review proposals and the duplicate removal, before approval | Awaiting verification |
| 5 | `dqc-05-reconciliation.png` | **Reconciliation** → *Internal invoice ledger (synthetic)* vs *Bank payments (synthetic)* | The discrepancy table | Awaiting verification |
| 6 | `dqc-06-eval-results.png` | **AI Evaluation** → *AI responses with answer key and rubric (synthetic)* → **Run evaluation** → *Per-response results* | Pass, fail and needs-review per model, with failed checks | In development |
| 7 | `dqc-07-eval-review-queue.png` | Same → **Human review queue** tab; enter the four demonstration decisions and notes from Case Study B | Decision and Notes columns filled | In development |
| 8 | `dqc-08-eval-pass-rates.png` | Same → **Check pass rates** tab (Model A vs B and the sign test) | Per-check rates and the comparison caveat | In development |
| 9 | `dqc-09-analysis.png` *(optional)* | **Analysis** → *Sales records (synthetic, 240 records)* | Profile or correlation chart | Awaiting verification |
| 10 | `dqc-10-exports.png` *(optional)* | Scan results → **Prepare Excel report**, with the download buttons visible | The export options | In development |

Leave the *AI-assisted review (not enabled)* tab as it is, or capture it only to show that it is disabled by design.

## Robotics Lab (6–8 shots)

Run it from the latest checkpoint branch (`feature/virtual-human-lab-phase2b-prep`) without switching the branch in your main clone; I can do this from a `git archive` export:

```
.venv\Scripts\python.exe -m streamlit run robotics_lab/dashboard.py --server.address 127.0.0.1 --server.port 8728
```

The Virtual Human pages need WebGL, so they must be captured in a visible (non-headless) browser. Keep the status line *"Simulation only · Pelvis fixed to a laboratory fixture"* in frame where it appears.

| # | File name | Track → page → steps | What must be visible | Label |
|---|---|---|---|---|
| 1 | `rob-01-lab-home.png` | Physical Robot → **Laboratory Home** | Overview and status line | Prototype |
| 2 | `rob-02-humanoid-controls.png` | Physical Robot → **Virtual Humanoid** | MuJoCo render, Start / Pause / Step / Reset, camera selector, telemetry | Prototype |
| 3 | `rob-03-humanoid-joint.png` | Same → set a joint target (left elbow 0.6) → **Step** | The moved pose, target vs measured, torque | Prototype |
| 4 | `rob-04-missions.png` | Physical Robot → **Robotics Missions** → run *Move the left elbow* | The pass result and the 8-stage roadmap | Prototype |
| 5 | `rob-05-designer.png` | Physical Robot → **Robot Designer** | Joint structure and the hardware plan (components "unassigned") | Prototype (planning) |
| 6 | `rob-06-ai-control.png` | Physical Robot → **AI Control Center** | Capability statuses: simulated / interface / planned / disabled | Prototype |
| 7 | `rob-07-virtual-world.png` | Virtual Human → **Virtual World** | The 3D apartment and character, with the "No AI model connected" line | Prototype |
| 8 | `rob-08-architecture.png` *(optional)* | Virtual Human → **Architecture & Roadmap** | Capabilities, privacy and plans | Prototype / Planned |

Every Robotics caption will say "simulation" or "prototype", and none will imply hardware exists.

## Music Practice Coach: lead sheet during playback

This needs no sign-in; it runs in local mode from a `dev` export, like the existing Music shots. It does need audio playback. A headless browser may block autoplay, so it uses a visible browser or the Chromium flag `--autoplay-policy=no-user-gesture-required`.

| # | File name | Steps | What must be visible | Label |
|---|---|---|---|---|
| 1 | `mus-08-leadsheet-follow.png` | Backing Track → any catalog song → **Lead sheet** set to open on play → **Play Backing Track** → wait for bar 4–6 | The Live Follow-Along lead sheet with the current bar or chord highlighted | Development preview |
| 2 | `mus-09-leadsheet-keycycling.png` *(optional)* | As above with **Key Cycling: On**, captured just after a key change | Lead-sheet chords in the new key, with the cycle console | Development preview |
| 3 | `mus-10-leadsheet-written.png` *(optional)* | Alto Saxophone with written charts on, then play | Written-key chords on the lead sheet while the band sounds concert pitch | Development preview |

These features exist only on Music `dev`. Production (`main`) runs the July 2026 feature set, so the label stays "Development preview" until `dev` is merged and verified.

## After capture

I will review each image for privacy, crop the sidebar, optimise it, add captions and status labels, update `projects.json`, re-run `validate-positioning.py`, `check-links.py` and `verify-site-browser.py`, and then replace the engine-output tables and renders, or keep them alongside the new shots, as you prefer.
