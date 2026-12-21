# Business Services release candidate (December 20, 2026)

Branch `business/services-2026-12-20`, built on production `ad49652`. Not pushed, merged or deployed. Publishing needs the owner's explicit approval.

## What changes for visitors
- New: `services.html`, `demos.html`, six demonstration pages, ten industry pages, and a social preview card.
- The homepage opens with business services. "Roles I'm Seeking", "At a Glance" and availability moved to the Founder page (`career-profile.html`); nothing was deleted.
- The Data Quality Checker entry now says its 11 documented limitations are fixed (reproduction script run on `cd77949`: 0 of 11 reproduce).

## Verified results (fictional samples; answer keys committed in `e9c3e37`, before the first run)
| Demonstration | Input | Result | Missed | False alarms | Time |
|---|---|---|---|---|---|
| A Data quality | 427 records, 65 planted errors | 59 found by the automatic scan, 65 with client rules and a calculation check | 0 | 1 | under 1 s |
| B Documents | 31 documents, 236 printed values, 19 planted problems | 229 values read, 7 left blank, 0 wrong; 17 problems found before review, 19 after | 2 before review, 0 after | 9 before review, 0 after | 68 s (2.2 s each) |
| C Excel | 4 workbooks, 241 records, 8 planted issues | 1,446 of 1,446 cells correct; control total matches; 8 issues found | 0 | 0 | about 1 s |
| D Reconciliation | 160 invoices, 156 payments, 155 bank lines, 44 planted discrepancies | 44 found | 0 | 0 | under 1 s |
| E Radiology administration | 23 documents, 253 printed values, 8 planted situations | 253 values read; 8 handled | 0 | 0 wrong; 17 routine confirmations | 45 s (1.9 s each) |
| F Reporting | 900 sales records, 4 built-in patterns | All 4 reported with their statistics | - | - | under 1 s |

Limits: the samples and keys were written by us. Reviewer steps use the answer key. The radiology samples are tidy typed forms; unfamiliar layouts read less well until set up, so real forms need a setup step. Handwriting is not covered. In A, the calculation rule was written knowing that kind of error was planted.

## Engines
Data Quality Checker `cd77949` and the general document extractor `90e6258`, run unmodified from exports. Their source code is not in this repository. No client-specific module, configuration or material was used.

## Publish (only after approval)
1. `git checkout master && git merge --ff-only business/services-2026-12-20`
2. `git push origin master` (the existing Pages workflow publishes `Portfolio Website/`)
3. Check the public pages, then use `business/OUTREACH_LINKS.md`.

## Roll back
Previous production is `ad49652` (local tag `portfolio-prod-pre-business-2026-12-20`): `git revert --no-edit ad49652..HEAD`, then push.
