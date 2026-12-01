# AI Data Quality Checker — Defect & Improvement Tracker

| | |
|---|---|
| Application | Daniel AI Data Quality Checker (private repository, `dev` branch) |
| Version reviewed | commit `7bcc444` (2026-11-29) |
| Found during | Portfolio case-study preparation, 2026-12-01 |
| Reproduction | `python scripts/dqc-defect-repro.py <checker clone>` (read-only; asserts the current behaviour of every item below; exit code = number still reproducing) |
| Status | **All open.** The application was deliberately not modified during the portfolio refresh. |

**Severity scale**
- **High**: produces a wrong pass/fail or wrong recommendation that a reviewer could plausibly accept.
- **Medium**: misses a real problem that the tool claims to cover, or tools disagree.
- **Low**: an edge case or small-sample gap with limited impact.

## Summary

| ID | Area | Title | Severity |
|---|---|---|---|
| DQC-001 | AI evaluation | Review-band boundary decided by floating-point error | **High** (raised from Low, Dec 1) |
| DQC-002 | AI evaluation | Default exact-match check fails correct answers | **High** |
| DQC-003 | Scan · contact | Likely email-domain typos not flagged | Medium |
| DQC-004 | Scan · contact | `mailto:` prefix accepted as a valid email | Medium |
| DQC-005 | Scan · contact | Invalid phone-number lengths accepted | Medium |
| DQC-006 | Scan · numbers | Currency-formatted numeric columns skip all numeric checks | **High** |
| DQC-007 | Scan · text | Case-only label variants missed in small files | Low |
| DQC-008 | Scan · text | Misspelled rare category label missed | Low |
| DQC-009 | Scan vs cleaning | Placeholder tokens (`N/A`) treated inconsistently | Medium |
| DQC-010 | Scan · text | Spelling rule suggests an antonym (`inactive` → `Active`) | **High** |
| DQC-011 | Sign-in | Configuration error shown as a credentials problem; cause not logged | Low (added Dec 1) |

---

### DQC-001 — Review-band boundary decided by floating-point error
- **Severity:** **High.** It was originally rated Low and re-assessed on 2026-12-01 for its impact on AI-evaluation decisions; see the impact analysis below.
- **Where:** `src/evaluation.py`, `score_response`: `abs(score - config['pass_threshold']) < config['review_band']`
- **Expected:** A score exactly on the band edge (threshold ± band) is classified by a documented rule, inclusive or exclusive, and the same way on both sides.
- **Actual:** With threshold 0.80 and band 0.05, a score of **0.85** goes to *Needs review*, because `0.85 − 0.80 = 0.04999999999999993`. A score of **0.75** does not (`0.050000000000000044`), so it is **automatically failed with no human review**. The two edges behave differently.
- **Impact analysis:** The routing rule was swept with `scripts/dqc-defect-repro.py` across 40 settings (thresholds 0.50–0.95 in steps of 0.05; bands 0.01, 0.02, 0.05, 0.10) and every 4-decimal score from 0 to 1. The engine rounds scores to 4 decimals.
  - **Against the documented reading** ("scores within the band go to review", i.e. inclusive), 50 boundary scores are decided automatically instead of being reviewed: **25 auto-pass and 25 auto-fail**.
  - **Against the code's literal exclusive `<` rule**, 29 boundary scores are sent to extra review. That direction is conservative.
  - **17 of the 40 settings** treat their two edges asymmetrically, so behaviour depends on the number chosen, not on a rule.
  - **Exposure is high at the defaults.** With equal-weight checks, a response that passes 3 of 4 checks scores exactly 0.75, which is the default lower edge. Borderline responses are therefore routinely auto-failed while their 0.85 counterparts are reviewed. That changes pass rates and the contents of the human review queue, and a reviewer has no signal that it happened.
  - Not affected: pass ↔ fail is never flipped directly, and the Model A vs B comparison uses raw scores, not statuses.
- **Example:** Case Study B, item Q6 Model A. Weighted score 0.85 produced the reason "Score 0.85 is close to the pass threshold 0.80".
- **Proposed improvement:** Compare on rounded values (for example, round the difference to 9 decimal places) or use `Decimal`. State in the UI and docs whether the band edge is inclusive.
- **Acceptance criteria:**
  1. The rule is written down as inclusive or exclusive, and the docs and UI help text say which.
  2. Across all 40 settings in the impact sweep, every score's routing matches exact decimal arithmetic (0 differences), and both edges of every band are classified identically.
  3. Unit tests cover both edges and a value just inside each edge, including 3-of-4-checks = 0.75 at the defaults.

### DQC-002 — Default exact-match check fails correct answers
- **Severity:** High. It mis-scores the stronger model and could be accepted as-is.
- **Where:** `src/evaluation_ui.py` line ~123. When an answer-key column is mapped, the seed adds a global `{'type': 'exact_match'}`.
- **Expected:** A correct answer is not failed because of its format. Multiple-choice, numeric and open-ended questions are compared with a check suited to their type, or routed to review.
- **Actual:** "B) Mars" fails against the key "B". A correct 12-word summary fails exact match against a paraphrased reference. In the bundled sample, default settings give Model A 4 pass / 3 fail; a type-appropriate rubric gives 5 pass / 1 fail.
- **Example:** `samples/automation/ai_eval_responses.csv`, items Q5 and Q6 (Case Study B, steps 2–4).
- **Proposed improvement:**
  - Infer the answer-key check per row: `choice_match` when the key is a single letter A–E, `numeric_match` when it is numeric, and `token_f1` or `contains_reference` for longer text. Otherwise default to *Needs review* instead of *Fail*.
  - Warn when `exact_match` is applied to references longer than about five words.
- **Acceptance criteria:**
  1. With default settings on `ai_eval_responses.csv`, Q5 Model A passes and Q6 Model A is not failed by an exact-match check.
  2. Rows whose key type can't be inferred go to review with a stated reason.
  3. Existing evaluation tests are updated, not weakened.

### DQC-003 — Likely email-domain typos not flagged
- **Severity:** Medium
- **Where:** `src/scanner.py` `valid_email` is a syntax-only check. `src/cleaning.py` already has `_domain_typo`, but the scan doesn't use it.
- **Expected:** `ben.ortiz@gmial.com` is flagged *Needs review* ("domain may be a typo of gmail.com"). The address is not changed automatically.
- **Actual:** No scan finding. The cleaning helper does return `gmail.com` for the same domain.
- **Example:** `samples/automation/messy_customers.csv`, record 3.
- **Proposed improvement:** Call the shared domain-typo helper from the scan's contact checks with a *Needs review* severity, and keep the known-domain allow-list.
- **Acceptance criteria:**
  1. `gmial.com`, `gmal.com`, `yaho.com` and `hotmial.com` are flagged *Needs review*.
  2. `gmail.com`, `example.test` and company domains are not flagged.
  3. Scan and cleaning give the same verdict for the same domain.

### DQC-004 — `mailto:` prefix accepted as a valid email
- **Severity:** Medium. It breaks mail merges and imports.
- **Where:** `src/scanner.py` `valid_email`. The regex `[^\s@]+@[^\s@]+\.[^\s@]+` allows a colon in the local part.
- **Expected:** `MAILTO:hiro@example.test` is flagged *Likely error* ("URI prefix copied with the address"), with the suggestion `hiro@example.test` to confirm.
- **Actual:** Accepted as valid. `valid_email('MAILTO:cy@example.test')` returns `True`.
- **Example:** `messy_customers.csv`, record 11.
- **Proposed improvement:** Detect a case-insensitive `mailto:` prefix explicitly. Have the cleaning tool propose stripping it, as a *safe* change.
- **Acceptance criteria:**
  1. `mailto:` and `MAILTO:` prefixed values are flagged in the scan.
  2. Cleaning proposes removing the prefix.
  3. Ordinary addresses are unaffected.

### DQC-005 — Invalid phone-number lengths accepted
- **Severity:** Medium
- **Where:** `src/scanner.py` contact checks. The rule accepts any number with 7–15 digits.
- **Expected:** When a column's numbers are predominantly North American (10 digits, or 11 starting with 1), a 9-digit value such as `555-234-567` is flagged *Needs review*. Numbers written in international `+` format are allowed.
- **Actual:** Not flagged. Also, the documentation says phone checks "cover North American numbers only", but the code applies a generic length range, so the docs and the behaviour disagree.
- **Example:** `messy_customers.csv`, record 5.
- **Proposed improvement:** Infer the column's dominant numbering format and flag values whose digit count departs from it. Correct the documentation to describe the real rule.
- **Acceptance criteria:**
  1. In a NANP-dominant column, 9- and 12-digit values without `+` are flagged *Needs review*.
  2. `+44 20 7946 0958` is not flagged.
  3. Extensions (`x23`) are still tolerated.
  4. The docs match the behaviour.

### DQC-006 — Currency-formatted numeric columns skip all numeric checks
- **Severity:** High. It is silent loss of coverage on exactly the columns spreadsheet QA cares about.
- **Where:** `src/scanner.py` `infer_columns`. A column becomes numeric only if its values parse as plain numbers, so `$1,234.50` and `(45.00)` make it *text*.
- **Expected:** The column is recognised as currency, and numeric checks run:
  - the accounting negative `(45.00)` is flagged *Needs review*;
  - `12,34` is flagged as an ambiguous decimal separator;
  - `310.256` is flagged for currency precision;
  - `#N/A` is still flagged.
- **Actual:** The column is profiled as text ("No strong type evidence"). Only `#N/A` is caught, by the spreadsheet-error rule; no numeric, range or outlier check runs on the column.
- **Example:** `messy_customers.csv`, `lifetime_value` (Case Study A, step 5).
- **Proposed improvement:** Add a currency/number profile that reuses `cleaning.standardize_number` (currency symbols, thousands separators, parentheses negatives), report the inference as an assumption, and then apply the normal numeric checks.
- **Acceptance criteria:**
  1. `lifetime_value` in `messy_customers.csv` is profiled as currency.
  2. The four values above each produce the stated finding.
  3. A genuinely free-text column is not mis-profiled.

### DQC-007 — Case-only label variants missed in small files
- **Severity:** Low
- **Where:** `src/scanner.py` `label_variant` requires the most common form to appear at least 3 times and at least 3 times as often as the variant.
- **Expected:** A category column that mixes casings of the same label (`South` / `SOUTH`, `West` / `west`) gets a *Needs review* consistency finding, even when no single form dominates.
- **Actual:** Only `north` (against `North` ×3) is flagged. `SOUTH`, `west` and `east` are not.
- **Example:** `messy_customers.csv`, `region`. The repro script uses a seven-record version.
- **Proposed improvement:** When no form dominates, emit one column-level *Needs review* finding listing the variant groups.
- **Acceptance criteria:**
  1. Every casing variant group in `region` is reported.
  2. The existing majority-based *Likely error* behaviour is unchanged.

### DQC-008 — Misspelled rare category label missed
- **Severity:** Low
- **Where:** `src/scanner.py` spelling suggestions need a candidate label that appears at least 3 times, compared case-sensitively.
- **Expected:** `Inactve` is flagged as a possible misspelling of `inactive` / `Inactive`.
- **Actual:** Not flagged, because no correctly spelled form reaches 3 occurrences when counted case-sensitively.
- **Example:** `messy_customers.csv`, record 4.
- **Proposed improvement:** Count candidates case-insensitively (pool `inactive` + `Inactive`) before applying the frequency threshold.
- **Acceptance criteria:**
  1. `Inactve` is flagged *Needs review* with `inactive` as the candidate.
  2. Genuinely distinct rare labels are not flagged.

### DQC-009 — Placeholder tokens treated inconsistently between scan and cleaning
- **Severity:** Medium. Two tools in the same product disagree about the same cell.
- **Where:** `src/cleaning.py` treats `n/a`, `na`, `null`, `none`, `-`, `?` and `#n/a` as missing. The scanner's missing-value check only treats blank and whitespace as missing.
- **Expected:** `N/A` in a required `name` column is reported as missing information by the scan, consistent with cleaning.
- **Actual:** The scan finds nothing for record 6 `name`, while cleaning proposes `N/A → blank` as a missing token.
- **Example:** `messy_customers.csv`, record 6.
- **Proposed improvement:** Move the missing-token list into a shared module that both tools use, and show which tokens were treated as missing.
- **Acceptance criteria:**
  1. Both tools give the same missing/present verdict for every token in the shared list.
  2. A test enforces this.

### DQC-010 — Spelling rule suggests an antonym
- **Severity:** High. Accepting the suggestion would invert a record's meaning.
- **Where:** `src/scanner.py` spelling suggestions use `SequenceMatcher` similarity ≥ 0.82, and `inactive` against `Active` scores above that threshold.
- **Expected:** Correctly spelled `inactive` is not suggested to be `Active`. A suggestion is never made when the rare label equals the candidate with a negating prefix (in-, un-, non-, dis-).
- **Actual:** Record 5 `inactive` is flagged *Needs review* with "Confirm whether 'Active' was intended", while the real misspelling `Inactve` (DQC-008) is missed.
- **Example:** The repro script's seven-record fixture (`status` column).
- **Proposed improvement:** Exclude negation-prefix pairs. Prefer candidates that differ by edit operations within the word body rather than by a prefix. Consider a small domain vocabulary for status fields.
- **Acceptance criteria:**
  1. `inactive`, `unpaid`, `nonactive` and `disabled` are never suggested to become their antonym.
  2. DQC-008's `Inactve` → `inactive` suggestion still works once DQC-008 is fixed.


### DQC-011 — Configuration error shown as a credentials problem; cause not logged
- **Severity:** Low. No wrong data result, but it cost a diagnosis cycle and could send a user to reset a password that isn't the problem.
- **Found:** 2026-12-01, during the portfolio screenshot session. The local copy had blank sign-in settings.
- **Where:** `app.py` `enter_suite()` wraps `suite_login()` in a bare `except Exception:` that only sets `_login_error`. The form then shows a fixed message.
- **Expected:**
  - Configuration failures (missing or invalid URL or key, privileged key) are distinguishable from authentication failures (wrong email or password, unconfirmed account) and from network errors. Show a safe, specific message, for example "Sign-in is not configured on this server".
  - The cause is logged on the server without credentials, tokens or keys.
  - No information that helps account enumeration is revealed.
- **Actual:** With empty `[suite_activity]` settings, `auth_configuration()` raises "Suite authentication is not configured." before any network call. The user sees "Unable to sign in. Check your credentials and Suite authentication configuration. No access was granted." and the server log is empty.
- **Example:** Run the app with the template `secrets.toml` (blank values) and submit any email and password.
- **Proposed improvement:**
  - Catch the configuration `ValueError`s separately, and show a "not configured" message only to the operator.
  - Log the exception class and a redacted reason with `logging`.
  - Keep a single generic message for credential failures.
- **Acceptance criteria:**
  1. Blank or invalid settings produce a distinct "not configured" message and a server log line, with no secret values.
  2. Wrong credentials still produce one generic message that doesn't say whether the email exists.
  3. Tests cover the configuration-error, credential-error and network-error paths.
- **Resolution of the triggering incident (configuration, not code):** On owner approval (Option A), the local `.streamlit/secrets.toml` was given the shared Suite project's URL and public publishable key, for authentication only, copied from the Robotics Lab's local configuration without displaying them. The file is git-ignored, and the cloud library stays disabled.

---

## Other discrepancies noted (by design or documentation)

- **Sparse records:** Record 6 has five blank fields, but only `email` is reported. Requiredness is inferred only for columns that are at least 95% complete. *Suggestion:* add a record-level *Needs review* signal when most fields are blank.
- **Benchmark scope:** The 100-record benchmark has no spelling or phone cases (its own report says so). Cases DQC-005, DQC-007, DQC-008 and DQC-010 would not be caught by it. *Suggestion:* add them to the fixtures above.
- **Ambiguous decimals and dates:** `12,34`, `Jan 9 2024`, `7 March 2024` and `01/02/24` are flagged (or should be, per DQC-006) without guessing. This is the right behaviour, and should be kept.

## Verification of this tracker

Every *Actual* statement above was produced by `scripts/dqc-defect-repro.py` against commit `7bcc444`. Run on 2026-12-01: **11 of 11 cases reproduce** (DQC-011 added the same day). The DQC-001 impact sweep is part of the script's output. Re-run it after each fix; a fixed case prints `FIXED`.
