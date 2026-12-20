# Phase 3 – Change Impact Analysis

**Course:** CSC 4110 – Software Engineering  
**Team:** Team 3 – Nonprofit Grant Tracker  
**GitHub:** https://github.com/Dev71848212/grant-tracker  
**Jira Sprint:** TC Sprint 9 (planned)  
**Change requests:** TC-53, TC-54, and TC-55

## 1. Introduction

For Phase 3, our team is continuing the Grant Tracker application we built in Phase 2. We are not starting a new application. Our current project uses React for the frontend, Django for the backend, and SQLite to save information. We also used design patterns such as Memento, Strategy, and Factory Method.

The Phase 3 RFP describes changes to SafeZone incident reports. Since our existing application tracks grants, we are planning to apply the same ideas to grant records. This is our team's proposed adaptation, and we should confirm with the instructor that using grants instead of incident reports is acceptable.

Before changing any code, we reviewed what each request would involve, which parts of our application might need updates, and what tests we would need. The estimates below are initial story-point estimates, not actual hours spent.

## 2. CR-1 – Add an Escalated Status (TC-53)

**Story points:** 8 (planned)  
**Proposed owner:** Muhammad Bazzi

### What the change means

Right now, our grant application tracks statuses such as Researching, Drafting, Submitted, Awarded, and Declined. For this request, we would add a review and escalation process. A grant that needs extra attention could be marked **Escalated**. An administrator would receive a notification, and only an administrator would be allowed to resolve it.

### Code we expect to change

- `backend/clients/models.py`: add the needed grant statuses and a way to store notifications.
- `backend/clients/views.py`, `serializers.py`, and `urls.py`: add the API actions for escalation and resolution, including permission checks.
- A new workflow/service module: handle which status changes are allowed.
- A new notification module: create a notification when a grant is escalated.
- React grant and deadline screens: show the new status and actions.
- Database migrations and unit tests.

### Design patterns involved

This request connects to the **State** pattern because grants move between different statuses. It also connects to the **Observer** pattern because an escalation needs to notify an administrator. We did not build full State and Observer implementations in Phase 2, so this request will likely take more work than simply editing a status label.

### How we will test it

We will test that an escalated grant is saved correctly, an administrator gets a notification, a regular user cannot resolve it, and an administrator can. We will also check that the status is still saved after restarting the application and that the existing grant features still work.

**Main challenge:** Adding administrator permissions correctly on the backend, not just hiding a button in React.

## 3. CR-2 – Export Grants as JSON (TC-54)

**Story points:** 5 (planned)  
**Proposed owner:** Samuel Womack

### What the change means

We want users to be able to export their grant records as a JSON file. JSON is a common format for storing and sharing structured data. This would help someone review or transfer grant information without copying each record manually.

### Code we expect to change

- A new export module, such as `backend/clients/export_strategy.py`, to prepare JSON data.
- `backend/clients/views.py` and `urls.py`: add an export endpoint.
- `frontend/src/api.js` and the grant-list screen: add an **Export JSON** action.
- Tests for the JSON response and the exported data.

### Design pattern involved

We plan to use the **Strategy** pattern so the export format is handled separately from the main grant logic. That way, another format could be added later without rewriting the export feature. Our existing Strategy pattern deals with deadline reminders, so this would be a separate use of the same design idea.

### How we will test it

We will check that the downloaded file is valid JSON, contains the correct grant information, handles an empty list, and formats dates correctly. We will also check that users cannot export records they should not have access to.

**Main challenge:** Making sure the JSON contains useful information without exposing private data.

## 4. CR-3 – Restore Photo Lists with Undo/Redo (TC-55)

**Story points:** 8 (planned)  
**Proposed owner:** Haitham Muhsin

### What the change means

We already added Undo and Redo functionality during Phase 2 using the **Memento** pattern. The new requirement is to store a list of photo or attachment filenames for a grant. If a user changes that list, Undo should bring back the previous list exactly, including the order of the filenames. Redo should bring back the changed list.

### Code we expect to change

- `backend/clients/models.py`: add a field to store photo filenames in SQLite, with a database migration.
- `backend/clients/grant_memento.py`: include the filename list when creating or restoring a snapshot.
- A history service/Caretaker: manage Undo and Redo without directly reading the snapshot's contents.
- `backend/clients/serializers.py` and `views.py`: make the updated list available through the API.
- React grant form: let users view and edit the filename list.
- Tests for Undo, Redo, and saved data.

### Design pattern involved

This request mainly tests **Memento**, which is supposed to save a previous version of an object so it can be restored later. One important detail is copying the filename list instead of keeping a reference to the same list. Otherwise, changing the current list could accidentally change the saved snapshot too.

### How we will test it

We will create a grant with multiple photo filenames, edit the list, and use Undo to check that the original names and order come back. Then we will test Redo, empty lists, and saving/reloading from SQLite. We will also rerun the existing grant Undo/Redo tests to make sure the older fields still restore correctly.

**Main challenge:** Updating our existing Undo/Redo feature without breaking the version history we already built.

## 5. How We Plan to Complete the Changes

1. **Planning:** Keep these three Jira stories in Sprint 9 and confirm our estimates and assignments. Commit this file as `docs/impact_analysis.md` **before any change-request code is merged**.
2. **Automated testing:** Set up GitHub Actions to run linting, tests, and a minimum 80% coverage check for pull requests.
3. **Implementation:** Work on the requests in separate branches named with their Jira keys. Each pull request needs a real teammate review before merging.
4. **Release:** When the changes are tested and merged, create the GitHub **v1.1** release with release notes.
5. **Evidence and reporting:** Record actual results in `docs/change_report.md`, including the effort compared with estimates, files changed, code added/removed, commit-to-merge time, failures, and Sprint 9 progress. Capture the required Jira/GitHub/application screenshots in the evidence document.

## 6. Conclusion

The main purpose of Phase 3 is to see whether the design patterns from Phase 2 actually make our application easier to change. We think CR-3 will let us build on our existing Memento work, while CR-1 will require more new code because we do not have a complete escalation and notification system yet. CR-2 should be more straightforward since we can keep the export logic separate from the rest of the application.

These are our expectations before coding. After the changes are finished, we will compare the actual work and test results with our estimates instead of just saying the patterns helped. At this stage, none of the three changes or the v1.1 release are being claimed as completed.
