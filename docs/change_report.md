# Phase 3 Change Report — Team 3 Grant Tracker

**Course:** Wayne State University CSC 4110, Software Engineering  
**Status:** Updated from verified GitHub/Jira evidence on December 21, 2026 (Eastern time).  
**Repository:** https://github.com/Dev71848212/grant-tracker  
**Phase 3 evidence document:** `Team3_Phase3_Evidence.docx`  

> **Scope note:** The supplied Forestview SafeZone Phase 3 assignment describes incident reports. Team 3 implemented corresponding grant-record behaviors in Grant Tracker. Instructor approval of this adaptation has not been independently confirmed.

## 1. Scope, initial analysis, and delivered changes

The three planned requests were **CR-1 / TC-53: grant escalation and administrator notification (8 points)**; **CR-2 / TC-54: JSON export (5 points)**; and **CR-3 / TC-55: photo-filename Undo/Redo (8 points)**. Their planned total was **21 story points**. The impact analysis at `docs/impact_analysis.md` was originally committed on **December 20, 2026** (`c8d4abc`, 19:09:06 UTC), before the first CR implementations. The application uses React/Vite, Django REST Framework, and SQLite. Phase 2 established a Memento, deadline-reminder Strategy, and Factory Method baseline.

The CR implementations were developed on Jira-keyed branches and in focused pull requests: **PR #5 (TC-53)**, **PR #4 (TC-54)**, and **PR #3 (TC-55)**. These are still open as *stacked* PR records, not individually merged PRs. **Integration PR #6** bundled their changes, was approved by teammate `moebazzi321313-sketch` on December 21, 2026, and merged into `main` at **23:52:04 UTC on December 21** (merge commit `0c4a0ec`). It is not accurate to describe PRs #3–#5 as independently merged. GitHub `v1.1` was published at **00:08:45 UTC on December 22** (evening of December 21 Eastern).

## 2. Measured change cost (RFP Section 11.5)

| Metric | CR-1 / TC-53 | CR-2 / TC-54 | CR-3 / TC-55 |
|---|---:|---:|---:|
| Planned story points | 8 | 5 | 8 |
| Actual labor hours | Not logged | Not logged | Not logged |
| Jira points marked Done at Sprint 9 closure | 0 | 0 | 8 |
| Files touched by original focused CR commit | 12 | 6 | 7 |
| Additions / deletions in original focused commit | +393 / −8 | +167 / −0 | +162 / −2 |
| Original code churn (added + deleted) | 401 lines | 167 lines | 164 lines |
| Original focused commits counted | 1 | 1 | 1 |
| First focused CR commit (UTC) | Dec. 21, 01:11:37 | Dec. 21, 00:58:58 | Dec. 21, 00:31:37 |
| Elapsed first-commit-to-integration-merge time | 22.67 hours | 22.89 hours | 23.34 hours |
| Integration path | PR #6, merged | PR #6, merged | PR #6, merged |

**Measurement definitions and limitations:** The original incremental commit comparisons are `5dd1b9d..296bb3a` (CR-1), `3cd94f5..5dd1b9d` (CR-2), and `13f23f8..3cd94f5` (CR-3). These yield **732 changed lines across the three original CR commits**. Shared corrective commit `a18b586` changed nine files (**+189/−30 = 219 changed lines**) for photo-list presentation/validation and locking of resolved grants; it affects both CR-1 and CR-3 but is counted once, giving **951 lines of distinct commit churn** for this measured scope. Churn is not developer time. Lead time is elapsed clock time from each first focused commit to the *consolidated* PR #6 merge, not the merge of the still-open focused PR. No reliable labor-hour log exists, so it would be misleading to invent an actual-hours figure. Jira's Done story points are also not a substitute for labor hours or independent team acceptance.

**Classes/components touched:** CR-1 changed `GrantDraft` status handling, `AdminNotification` and migration 0008, `GrantDraftSerializer`, escalation/resolution/notification API views and routes, React status controls, and automated tests. CR-2 introduced `GrantJSONExportView`, its route, React export control and API helper, tests, and `docs/cr2_json_export.md`. CR-3 expanded `GrantDraft.photo_filenames`, migration 0007, `GrantDraftEditor`, immutable `GrantSnapshot`, serializers, Undo/Redo API behavior, React photo-filename editing, and regression tests.

## 3. CI, review, and release evidence

The **post-merge GitHub Actions main-branch run #50929359327 passed** for merge commit `0c4a0ec`: **82 backend tests passed**, measured backend coverage **95.88%** (displayed as 96% rounded), exceeding the required **80%**, and the React lint/build checks passed. The protected `main` branch requires a pull request, one approval, the Django test/coverage check, the React lint/build check, and conversation resolution. Screenshots 9–13 in the evidence document show the coverage, Actions run, approved merged integration PR, configured branch protection, and `v1.1` release. The individually Jira-keyed PRs #3–#5 remain open; accordingly, screenshot 11 only *partially* matches the request for an individually merged Jira-keyed CR PR.

**Change failure rate:** Using the RFP's definition (main merges that broke a required check or needed a verified follow-up fix divided by total main merges in scope), the observed post-integration result is **0 of 1 = 0%** for the single verified Phase 3 merge: the first main-branch CI run passed and no *post-merge* repair was identified in the collected evidence. This sample is too small to establish a dependable failure rate, and no production deployment or monitoring outcome was verified. The seven-test corrective patch `a18b586` occurred *before* this merge; it is pre-merge review remediation, not a failed main-branch merge. Recheck this metric if later merges or failures occurred.

## 4. Sprint 9 velocity and reliability

**Sprint 9, Jira ID 110**, was genuinely started and closed on **December 21, 2026 at 8:02 p.m. Eastern** (completion timestamp 2026-12-22 01:02:14 UTC). Its goal covered all three CRs, CI, reviewed PRs, and release v1.1. The official report recorded **2 issues Done and 9 incomplete**. Of the 21 planned CR story points, **TC-55 (8)** was Done; **TC-53 (8)** and **TC-54 (5)** remained To Do, even though their implementations were included in the merged GitHub release.

- **Observed Sprint 9 velocity:** 8 Jira-completed CR story points.
- **Commitment reliability for the planned CR scope:** 8 ÷ 21 = **38.1%**.
- **Remaining Jira estimate at sprint closure:** 13 points.
- **Comparison with Sprints 5–8:** **Not available.** Authentic closed Sprint 5–8 results were not verified, so a trend or numerical comparison cannot be asserted.

The sprint report and burndown are shown in evidence screenshots 14 and 15. The burndown was captured *during* the active sprint and shows the points recorded at that moment; screenshot 14 captures the later closed-sprint result. Screenshot 16 links to actual **individual** sprint review and retrospective notes in TC-69, not a verified full-team ceremony. These distinctions preserve the recorded sprint history rather than retroactively revising completion or claiming a meeting that did not occur. The change report should be linked from the Sprint 9 report in Jira if the project permits.

## 5. Did the design patterns reduce change cost?

**CR-3 (Memento):** The immutable `GrantSnapshot` and `GrantDraftEditor` gave the team a clear place to include a photo-filename list, preserve order, and avoid accidental list aliasing. The original change touched seven files with 164 changed lines, before shared UI/validation corrections. **Important limitation:** the currently integrated web/API path still manages persistent undo/redo in views rather than consistently delegating history to `EditHistory` or a dedicated caretaker service; persistent revision capping and strict memento encapsulation are not fully demonstrated. Thus Memento helped extension, but the Phase 2 caretaker critique remains relevant.

**CR-1 (escalation):** The original implementation touched 12 files and 401 lines. It added persistent administrator notifications, restrictions on resolution by non-admins, and lifecycle guarding, but much state/notification policy remains in Django views/serializers rather than a formal State-plus-Observer implementation. The review identified a resolved-record edit loophole that required a pre-merge cross-cutting correction. This was functional change delivery, but not evidence of a narrowly localized pattern extension.

**CR-2 (JSON export):** The original implementation touched six files and 167 lines. It provides usable JSON export, but it is a single endpoint rather than a swappable export Strategy interface/context. The client query filter is not an authorization boundary. It would overstate the work to claim that this change proves a fully interchangeable export strategy.

**Conclusion:** Of the three changes, Memento supplied the clearest reusable structure, but it did not eliminate persistence, UI, and validation work. Escalation required cross-layer edits, and JSON export was implemented directly rather than through the proposed Strategy abstraction. The measured file counts/churn and passing 95.88% CI coverage support a credible discussion of maintainability, not a claim that all three pattern promises were met. The remaining API authorization and Memento separation concerns should be addressed in future work rather than concealed in the evidence.

## Evidence links

- [Integration PR #6](https://github.com/Dev71848212/grant-tracker/pull/6) — approved and merged; 27 commits.
- [Focused CR-1 PR #5](https://github.com/Dev71848212/grant-tracker/pull/5), [CR-2 PR #4](https://github.com/Dev71848212/grant-tracker/pull/4), [CR-3 PR #3](https://github.com/Dev71848212/grant-tracker/pull/3) — Jira-keyed but still open.
- [Main-branch CI run #50929359327](https://github.com/Dev71848212/grant-tracker/actions/runs/50929359327).
- [GitHub release v1.1](https://github.com/Dev71848212/grant-tracker/releases/tag/v1.1).
- [Jira TC-53](https://wayne-team-mvl0lxdl.atlassian.net/browse/TC-53), [TC-54](https://wayne-team-mvl0lxdl.atlassian.net/browse/TC-54), [TC-55](https://wayne-team-mvl0lxdl.atlassian.net/browse/TC-55), [TC-69](https://wayne-team-mvl0lxdl.atlassian.net/browse/TC-69).

**Submission note:** This report must also be reflected in Section E of `Team3_Phase3_Evidence.docx` so that the repository report and submitted Word document agree. Phase 3's Section 11.8 calls for **one Word evidence document**, not a ZIP upload. The full application source should remain accessible in the shared GitHub repository for review/demo.
