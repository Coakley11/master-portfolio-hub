# AI Data Quality Checker — Benchmark Framework (future initiative)

**Status: plan only, not started.** It is separate from the portfolio refresh and from the defect tracker (`dqc-defect-tracker.md`). Nothing here has been implemented, and no results exist yet.

## Purpose

Replace ad-hoc and externally supplied test files with **owned, independently reviewed benchmark datasets** that measure how well the checker finds data-quality problems, and how well its AI-evaluation decisions agree with human reviewers. The results must be reportable honestly: per category, with uncertainty, and without implying general real-world accuracy.

## 1. Datasets

| Suite | Content | Size (initial) | Ground truth |
|---|---|---|---|
| **DQ-Core** | Synthetic customer, order, ledger and HR-style tables with planted problems in all nine scan categories | 5 files × 200–1,000 rows | A planted-issue manifest (cell-level), generated with the data |
| **DQ-Realistic** | Public-domain or openly licensed datasets (licence recorded) with problems found by human review, not planted | 3–5 files | A two-reviewer annotation with adjudication |
| **DQ-Clean** | Files believed clean, used to measure false positives | 3 files | Reviewer sign-off that no issues exist |
| **DQ-Edge** | Targeted cases: every item in the defect tracker (DQC-001–010), locale dates, currency formats, international phones, mixed casing, placeholder tokens, antonym pairs | 100–300 rows | The per-case expected verdict |
| **EVAL-Gold** | AI-response evaluation items (prompts, responses, answer keys, rubrics) across factual, numeric, multiple-choice, format, JSON and open-ended types | 200–500 items × 2 models | Two independent human pass/fail/needs-review labels plus a rubric score, adjudicated |

**Rules for every dataset**
- Provenance, licence and authorship are recorded in a `DATASET_CARD.md`.
- No employer, client, recruitment-test or personal data.
- The datasets are versioned, and ground truth is kept separate from the input files, so the scanner can never read the answers.

## 2. Independent review protocol

- Two reviewers annotate independently using a written labelling guide (category, severity, cell/row, rationale). Disagreements are adjudicated by a third pass, and adjudication notes are kept.
- Inter-annotator agreement (Cohen's κ, or Krippendorff's α for multi-class labels) is reported before any tool metrics. Low agreement means the guide gets revised, not the tool.
- Planted manifests (DQ-Core) are also spot-checked by a reviewer, because planting scripts can have bugs too.

## 3. Metrics

**Data-quality scan (against cell-level or row-level ground truth)**
- Per category and overall: **precision, recall, F1**, and true positives, **false positives** and **false negatives** with counts listed.
- Severity calibration: a confusion matrix of tool severity (Definite / Likely / Needs review) against the reviewer's severity.
- **False-positive rate on DQ-Clean** (findings per 1,000 cells).
- Matching rules are stated explicitly: whether a finding matches at cell level or row level, and how one problem that triggers several rules is counted.
- Bootstrap 95% confidence intervals for every proportion. Small categories are reported as counts, not just percentages.

**AI evaluation (against EVAL-Gold human labels)**
- Agreement between the automatic status and the human final status: overall accuracy, Cohen's κ, and the confusion matrix (pass / fail / needs-review).
- Per check type, precision and recall of *fail* (catching bad responses) and of *pass* (not failing good ones). This is the measure that would have caught DQC-002.
- **Review-routing quality:** the share of human-disagreed items that the tool sent to review (higher is better), and the share of review items that humans found trivially decidable (lower is better). Boundary behaviour is tested explicitly (DQC-001).
- **Model A vs B:** tool-preferred against human-preferred model per item, and agreement on the overall direction, with the existing sign test reported beside the human comparison.

## 4. Harness

- A `benchmark/` runner that executes the scanner, rules engine, cleaning and evaluation on each suite, and writes a machine-readable `results.json` and a human report (`REPORT.md`) recording the checker commit, dataset versions, settings and a hash of each input.
- Deterministic: same commit plus same data gives the same results. Run it in continuous integration on every change, and fail the build if a metric regresses beyond an agreed tolerance.
- Regression fixtures derived from the defect tracker. Every fixed defect gets a permanent benchmark case.

## 5. Reporting rules (what may be published)

- Report metrics **per suite and per category**, with confidence intervals and dataset descriptions. Never as a single "accuracy" headline.
- State limitations alongside results: synthetic vs real data, missing categories, and known gaps.
- Planted-issue recall (DQ-Core) is described as *coverage of planted conditions*, not real-world accuracy.
- Externally supplied files, such as the existing 100-record benchmark, are not used in published results unless their provenance and permitted use are confirmed.

## 6. Phases

| Phase | Deliverable | Exit criterion |
|---|---|---|
| 1 | Labelling guide, dataset cards, DQ-Edge from the defect tracker | DQ-Edge expected verdicts reviewed |
| 2 | DQ-Core generator and manifests; DQ-Clean | Planted manifests spot-checked |
| 3 | Benchmark runner, metrics, confidence intervals, report | Reproducible `results.json` for one commit |
| 4 | EVAL-Gold with two-reviewer labels and agreement statistics | κ reported; disagreements adjudicated |
| 5 | DQ-Realistic (licensed public data) | Licence and provenance recorded |
| 6 | Continuous-integration gating and a public summary page | Published summary follows section 5 |

## 7. Open questions for the owner

- Who are the reviewers (you plus one other person, or contracted annotators), and what time budget is available?
- Which real-world domains matter most for DQ-Realistic (sales, finance, HR, healthcare-like)?
- What regression tolerance should fail a build (for example, a recall drop of more than 2 points in any category)?
