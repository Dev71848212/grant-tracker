# Phase 2 — Main workflow sequence diagrams

These are the main workflows identified from the inspected React/Django project. The Memento behavior was unit/API tested; other flows reflect the existing code and should be demonstrated. The Strategy and Factory Method flows require installation of the proposed code package.

## 1. Create client profile
```mermaid
sequenceDiagram
 actor User
 participant UI as React client form
 participant API as api.js
 participant View as ClientProfileListCreateView
 participant Serializer as ClientProfileSerializer
 participant DB as SQLite
 User->>UI: Complete organization form
 UI->>API: createClient(fields)
 API->>View: POST /api/clients/
 View->>Serializer: Validate data
 Serializer->>DB: INSERT ClientProfile
 DB-->>View: Saved client ID
 View-->>UI: 201 client JSON
 UI-->>User: Show success
```

## 2. Create and edit grant draft
```mermaid
sequenceDiagram
 actor User
 participant UI as GrantTemplate.jsx
 participant API as api.js
 participant View as GrantDraftDetailView
 participant Serializer as GrantDraftSerializer
 participant Editor as GrantDraftEditor
 participant Rev as GrantRevision
 participant DB as SQLite
 User->>UI: Edit saved grant and click Update
 UI->>API: replaceGrant(id, form)
 API->>View: PUT /api/grants/id/
 View->>Serializer: Validate update
 Serializer->>Editor: Create from current fields
 Editor-->>Serializer: save() -> immutable GrantSnapshot
 Serializer->>Rev: INSERT undo snapshot; clear redo
 Rev->>DB: Save history
 Serializer->>DB: UPDATE GrantDraft
 DB-->>UI: Updated grant JSON
 UI-->>User: Saved
```

## 3. Undo / Redo (Memento)
```mermaid
sequenceDiagram
 actor User
 participant UI as GrantTemplate.jsx
 participant API as api.js
 participant View as GrantUndoView / GrantRedoView
 participant DB as SQLite
 participant Editor as GrantDraftEditor
 participant Snapshot as GrantSnapshot
 User->>UI: Click Undo (or Redo)
 UI->>API: undoGrant(id) / redoGrant(id)
 API->>View: POST /api/grants/id/undo|redo/
 View->>DB: Load current GrantDraft and latest stack entry
 DB-->>View: Current fields + prior snapshot
 View->>Editor: Create from current grant
 Editor->>Snapshot: save()
 Snapshot-->>View: Current immutable snapshot
 View->>DB: Push current snapshot onto opposite stack
 View->>Editor: restore(GrantSnapshot(saved JSON))
 Editor-->>View: Restored nine fields
 View->>DB: UPDATE GrantDraft; delete used revision
 View-->>UI: Updated grant
 UI-->>User: Refresh form and draft list
```

## 4. Deadline reminders (Strategy — after installation)
```mermaid
sequenceDiagram
 actor User
 participant UI as Reminders page
 participant View as DeadlineRemindersView
 participant DB as SQLite
 participant Context as ReminderService
 participant Strategy as DeadlineReminderStrategy
 User->>UI: Open reminders
 UI->>View: GET /api/reminders/
 View->>DB: Filter active grants by due date
 DB-->>View: Upcoming/overdue grants
 loop Each grant
  View->>Context: describe(title, deadline, days)
  Context->>Strategy: Choose overdue/today/future policy
  Strategy-->>View: Severity and text
 end
 View-->>UI: JSON reminders
 UI-->>User: List of reminders
```

## 5. Reporting requirement completion
```mermaid
sequenceDiagram
 actor User
 participant UI as Reporting.jsx
 participant API as api.js
 participant View as ReportingRequirementCompleteView
 participant DB as SQLite
 User->>UI: Mark reporting item complete
 UI->>API: update completion state
 API->>View: POST /api/reporting/id/complete/
 View->>DB: Read ReportingRequirement
 View->>DB: Set is_complete and completed_at
 DB-->>View: Saved requirement
 View-->>UI: Updated JSON
 UI-->>User: Show completion status
```

## 6. Organization-specific template (Factory Method — after installation)
```mermaid
sequenceDiagram
 actor User
 participant API as GET /api/grant-template/
 participant View as GrantTemplateInfoView
 participant Factory as get_template_creator
 participant Creator as GrantTemplateCreator
 participant Product as GrantTemplateInfo
 User->>API: Choose organization_type=student
 API->>View: GET request
 View->>Factory: Select creator
 Factory-->>View: StudentTemplateCreator
 View->>Creator: create_template()
 Creator->>Product: Build student hints
 Product-->>View: Template value object
 View-->>User: JSON hints for form fields
```

**Current limitation:** Factory Method will expose template data via API. It is not automatically displayed in React until the frontend is connected to that endpoint. Do not claim the React form already uses it.
