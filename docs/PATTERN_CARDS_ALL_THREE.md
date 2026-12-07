# CSC 4110 Phase 2 — Design Pattern Cards

**Team:** Team 3 — Nonprofit Grant & Funding Tracker
**Related Jira feature stories:** TC-20 (Memento), TC-26 (Strategy), TC-19 (Factory Method).
**Status:** All three patterns implemented and backend-tested (61 tests passed). Factory Method frontend integration still needs verification.

## Card 1 — Memento (Behavioral, implemented)
**Problem:** A grant writer can accidentally overwrite a budget, project goal, deadline, or other saved information.
**Solution:** `GrantDraftEditor` (Originator) creates a frozen `GrantSnapshot` (Memento). `EditHistory` (Caretaker) stores bounded in-memory snapshots; web endpoints instead use persistent `GrantRevision` rows for Undo and Redo.
**Classes:** `GrantDraftEditor`, `GrantSnapshot`, `EditHistory`, `GrantRevision`, `GrantUndoView`, `GrantRedoView`.
**Consequences:** Earlier grant versions can be restored after server restart; the trade-off is extra revision rows and more code for history and transactions. Persistent history is not currently capped at 20 entries.
**Jira story:** As a grant writer, I want Undo/Redo on saved applications so I can recover mistakes.
**Evidence:** `test_grant_memento.py` (5 tests), `test_grant_revision.py` (1 test), `test_grant_undo.py` (3 tests). Current backend suite: 61/61 tests passed. Browser Undo/Redo verified after fixing deadline date conversion.

## Card 2 — Strategy (Behavioral, implemented in backend)
**Problem:** Deadline reminders have different rules for overdue, due today, and upcoming grants. A large view `if/elif/else` grows harder to modify as reminder rules change.
**Solution:** `ReminderService` is the Context, `DeadlineReminderStrategy` is the Strategy interface, and `OverdueReminder`, `DueTodayReminder`, and `FutureReminder` are Concrete Strategies. The view asks the context to produce a severity and text.
**Classes:** `ReminderService`, `DeadlineReminderStrategy`, the three strategy classes, `DeadlineRemindersView`.
**Consequences:** Reminder logic can be tested independently and changed without rewriting the API endpoint. More classes are required for fairly small rules.
**Jira story:** As a grant coordinator, I want deadlines to be labeled as overdue, urgent, or upcoming so I can prioritize my work.
**Tests to run:** `python manage.py test clients.tests.test_deadline_strategy`; also rerun existing reminder tests and full suite.
**Demo:** Show a grant that is overdue, due today, and due in three days; explain how different strategies set the status.

## Card 3 — Factory Method (Creational, implemented in backend)
**Problem:** Different organization types need slightly different guidance when preparing a grant. Keeping the guidance in one big conditional or duplicating every form makes future changes harder.
**Solution:** `GrantTemplateCreator` defines `create_template()`. `NonprofitTemplateCreator`, `StudentTemplateCreator`, `CommunityTemplateCreator`, and `GeneralTemplateCreator` each return a `GrantTemplateInfo` product with suitable hint text. `GrantTemplateInfoView` exposes this through an API.
**Classes:** `GrantTemplateCreator`, four concrete creator classes, `GrantTemplateInfo`, `GrantTemplateInfoView`.
**Consequences:** New organization-specific templates can be added without modifying all existing creators, but more small classes are required. The frontend must explicitly call the endpoint to display these hints, so the current code package is backend-first.
**Jira story:** As a nonprofit or student grant writer, I want organization-specific prompt text so the grant form matches my organization's needs.
**Tests to run:** `python manage.py test clients.tests.test_grant_template_factory`; confirm API returns distinct hints by organization type.
**Demo:** Call `/api/grant-template/?organization_type=student` and `/api/grant-template/?organization_type=nonprofit` and compare returned prompts.

## Grading checklist for all patterns
Each pattern needs an actual Jira story, its role labels on the class diagram, passing tests, and a short walkthrough in the final demo. New patterns should not be represented as complete until merged with reviewed PRs and verified tests.
