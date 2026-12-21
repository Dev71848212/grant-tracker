# Phase 3 Change Report — Team 3 Grant Tracker

**Course:** Wayne State University CSC 4110 Software Engineering  
**Evidence cutoff:** December 21, 2026, approximately 1:30 p.m. America/Detroit; verify GitHub/Jira immediately before submission.  
**Repository:** https://github.com/Dev71848212/grant-tracker  
**Scenario note:** The supplied Phase 3 RFP describes SafeZone incident reports. Team 3 implemented corresponding grant-record behaviors in Grant Tracker. Instructor acceptance of this adaptation has not been independently verified.

## 1. Scope and design baseline

Phase 3 addresses three Jira stories: TC-53 (CR-1 escalation and administrator notification, planned 8 points), TC-54 (CR-2 JSON export, planned 5 points), and TC-55 (CR-3 photo-filename Undo/Redo, planned 8 points). The total of 21 points is a **planned estimate**, not delivered Sprint 9 velocity. The change impact analysis was committed as `docs/impact_analysis.md` at `c8d4abc` on December 20, 2026, before the three CR commits. Existing architecture: React/Vite user interface, Django REST Framework API, SQLite persistence; Phase 2 Memento, deadline-reminder Strategy, and Factory Method implementation.

## 2. Change-cost metrics (RFP Section 11.5)

| Measurement | CR-1 / TC-53 | CR-2 / TC-54 | CR-3 / TC-55 |
|---|---|---|---|
| Planned story points | 8 | 5 | 8 |
| Actual hours or points accepted | Not logged/accepted; N/A | Not logged/accepted; N/A | Not logged/accepted; N/A |
| Files touched in original CR commit | 12 | 6 | 7 |
| Original commit additions/deletions | +393 / -8 | +167 / -0 | +162 / -2 |
| Original code churn (added + deleted) | 401 lines | 167 lines | 164 lines |
| Original CR commits | 1 | 1 | 1 |
| First CR commit (Detroit local) | Dec 20, 8:11 p.m. | Dec 20, 7:58 p.m. | Dec 20, 7:31 p.m. |
| First commit to merge into main | N/A; open and unmerged | N/A; open and unmerged | N/A; open and unmerged |

Measured from GitHub commit comparisons `5dd1b9d..296bb3a` (CR-1), `3cd94f5..5dd1b9d` (CR-2), and `13f23f8..3cd94f5` (CR-3). These are per-change incremental comparisons, not the cumulative 26-commit PR #6 diff. A later **cross-cutting correction** at `a18b586` changed **9 files (+189/-30 = 219 changed lines)**. It added the visible photo-list UI, validation, and locking of resolved grants. That correction belongs to both CR-1 and CR-3 and is therefore reported separately; it is not counted twice as original CR cost. Total original incremental code churn across three CRs: **732 lines**; cross-cutting correction: **219 lines**; combined distinct commit churn: **951 lines**. These are lines changed, not hours of labor.

## 3. Files/classes and design-pattern impact

**CR-1 (TC-53; focused PR #5):** `GrantDraft` status choices; `AdminNotification` persistent model, Django admin and migration 0008; `GrantDraftSerializer`; `GrantEscalateView`, `GrantResolveView`, `AdminNotificationsView`, routes; React `GrantTemplate`, API and status labels; automated escalation tests and documentation. The shared correction adds `LOCKED_STATUSES` / `reject_if_locked` to prevent ordinary edit/delete/Undo/Redo on Escalated or Resolved grants and prevents deleting a client with such a grant. This provides a state transition rule and persisted notification but is not a formally factored State/Observer pattern implementation as proposed in the impact analysis. Anonymous users may initiate escalation in the current demonstration API; administrator resolution requires Django staff permissions.

**CR-2 (TC-54; focused PR #4):** Django `GrantJSONExportView` and route `GET /api/grants/export/?client=<id>`, React JSON export control and API helper, focused tests, and `docs/cr2_json_export.md`. JSON formatting and client-scoped filtering were tested, but the solution is a single JSON export path rather than an interchangeable Strategy interface/context. Client query parameters do not enforce authenticated ownership: the application is not suitable for multi-tenant public deployment as-is.

**CR-3 (TC-55; focused PR #3):** `GrantDraft.photo_filenames`, migration 0007, `GrantDraftEditor`/`GrantSnapshot` immutable Memento handling, serializer and Undo/Redo views, tests, and React photo filename field/list. The filenames are metadata, not uploaded image binaries. Copying into immutable snapshot state prevents photo-list aliasing, and the API validates lists of filenames. Persistent undo/redo handling remains in API views rather than a fully isolated database Caretaker service; any history cap mentioned in impact analysis should not be represented as implemented without verification.

## 4. Tests, quality, and observed defects

The original integrated branch had **75 backend tests passing**. Reviewer analysis identified three issues: photo filenames were absent from the UI; Resolved records could be changed through normal APIs/Undo; unvalidated photo JSON could corrupt history or trigger server errors. The corrective patch `a18b586` added seven tests; a subsequent reported local run had **82/82 Django tests passing**, with about **96% backend coverage** (as reported in the patch verification), above the **80% CI minimum**. GitHub Actions for the latest PR #6 head `a18b586` completed the Django tests/coverage and React lint/build successfully. React lint reported warnings but no errors. A passing CI gate does **not** demonstrate zero production failures or substitute for user-facing proof.

**Known limitations:** the app's general API has no complete end-user authentication; client-specific filtering is not access authorization; photo storage is filename metadata only; CR-1 and CR-2 did not implement all service/pattern abstractions described in the preimplementation impact analysis. The original RFP refers to SafeZone incident reports while the actual project uses grant records.

## 5. Lead time, change failure rate, velocity and commitment reliability

| Required metric | Observed result as of Dec 21, 2026 | Reason / calculation |
|---|---|---|
| Lead time for CR-1, CR-2, CR-3 | N/A | RFP measures from first change commit to **merge into main**; PRs #3-#6 remain open and none has a merge timestamp. |
| Change failure rate of main merges | N/A (0 qualifying CR merges / 0 merged CR changes) | Cannot compute a rate with a zero denominator. Reviewer fixes were caught before merge, not a change failure after main deployment. |
| Sprint 9 planned commitment | 21 points across three CR stories | Jira TC-53 8 + TC-54 5 + TC-55 8. Sprint 9 id 110 presently has future status and 11 issues, not an active or closed sprint. |
| Sprint 9 velocity | N/A | No authentic Sprint 9 close/accepted story-point outcome. Do not equate code passing tests with sprint velocity. |
| Sprint 9 commitment reliability | N/A | Planned points are known, but accepted/completed sprint points are not; no completed-sprint denominator. |
| Comparison with Sprints 5-8 | N/A | Sprints 5-8 with authentic closed results were not verified. Jira search currently shows Sprint 1 closed and Sprint 3 active; that does not supply a 5-8 comparison. |

## 6. Integration and evidence state

PR #6 targets `main` and includes the full development stack (26 commits at head `a18b586`); focused PRs #3/#4/#5 target prior development branches. All were **open**, with a reviewer requested but no submitted GitHub approval at this evidence cutoff. The most recent GitHub CI on PR #6 passed. The `main` branch was still unprotected and at `b833fe8`, and there was no published v1.1 release. This status must be updated after any genuine branch protection, review, merges, release, and main CI run. The original impact-analysis screenshot, its History, supporting CI screenshots, and open PR screenshots were captured, but those do not replace the required full 16 screenshot evidence set.

## 7. Conclusion: did the patterns make change easier?

The existing Memento abstraction provided an identifiable place to add the new photo list and to preserve immutable historical state. CR-3 needed seven initial files and 164 changed lines, plus cross-cutting UI/validation fixes, so the pattern aided localization but did not eliminate integration work. CR-1's authorization, persisted notification, database and UI changes crossed many layers (12 files/401 lines initially), and the reviewer found a lifecycle loophole requiring additional guards. CR-2 was smaller (six files/167 lines), but the current JSON-only endpoint does not demonstrate the planned export Strategy abstraction. Thus **Memento clearly aided extension**, while benefits from State/Observer and a swappable export Strategy **cannot be claimed** from the actual code. Quality is supported by passing automated tests, not by unverified release or sprint metrics.

**Verification pointers:** GitHub PRs #3, #4, #5 and #6; commits `c8d4abc`, `3cd94f5`, `5dd1b9d`, `296bb3a`, `a18b586`; Jira TC-53, TC-54, TC-55, TC-69, TC-70; `PR6_Fixes.pdf` and provided terminal output. Calculations treat original CR commits separately from the shared correction to avoid double-counting.
