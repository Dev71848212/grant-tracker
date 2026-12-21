# Phase 2 — Grant Tracker architecture overview

**Project:** Nonprofit Grant & Funding Tracker (Team 3), CSC 4110

The application uses a React/Vite browser interface and a Django REST Framework backend. Django models use SQLite for storage. Users can create nonprofit client profiles, save and edit grant drafts, track due dates/statuses, and complete reporting requirements.

```mermaid
flowchart TB
 U[User in browser] --> R[React/Vite UI: GrantTemplate, Reporting, Reminders]
 R --> A[frontend/src/api.js: fetch JSON over HTTP]
 A --> V[Django REST views: profiles, grants, reminders, reporting, undo/redo]
 V --> S[DRF serializers: validation and update logic]
 S --> M[Business behavior: GrantDraftEditor / GrantSnapshot]
 V --> P[Optional patterns: Strategy reminders / Factory Method templates]
 S --> O[Django ORM models]
 V --> O
 O --> DB[(SQLite: profiles, grants, revisions, requirements)]
```

## Layers

**UI:** React components show a four-step grant application wizard, saved drafts, deadline status, and reporting requirements. All HTTP calls go through the shared `api.js` helper.

**API / services:** Django REST views receive requests. Serializers validate input and save changes. The Memento classes implement grant snapshots; undo/redo views coordinate restoration in an atomic database transaction.

**Data:** Django ORM models `ClientProfile`, `GrantDraft`, `GrantRevision`, and `ReportingRequirement` persist the records in SQLite. The snapshot in `GrantRevision` is stored as JSON alongside a stack flag (`undo` or `redo`).

## Main API endpoints
- `GET/POST /api/clients/`; `GET/PATCH /api/clients/<id>/`
- `GET/POST /api/grants/`; `GET/PUT/PATCH/DELETE /api/grants/<id>/`
- `POST /api/grants/<id>/undo/`; `POST /api/grants/<id>/redo/`
- `GET /api/grants/upcoming/`; `GET /api/reminders/`
- `GET/POST /api/reporting/`; `POST /api/reporting/<id>/complete/`
- **After proposed Factory Method integration:** `GET /api/grant-template/?organization_type=student`

## Design decisions and limitations
Django ORM is the project's database access layer, rather than a separate `sqlite3` class specified in the original SafeZone RFP. This difference should be cleared with the instructor. Tests passed at the time of the shared logs (53 tests), but coverage percentage has not yet been measured. The two newly proposed patterns must be installed and tested before they can be listed as complete. Browser Undo/Redo was not manually tested.
