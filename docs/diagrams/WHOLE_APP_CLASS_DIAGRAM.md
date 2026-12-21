# Phase 2 — Whole-application UML class diagram

This diagram maps the Grant Tracker classes that have been inspected, plus the two **proposed new patterns** (Strategy and Factory Method). Confirm the proposed classes have been installed before calling them implemented. `+` denotes public members and `-` denotes internal members.

```mermaid
classDiagram
 direction LR
 class ClientProfile {
  +int id
  +str organization_name
  +str organization_type
  +str mission
  +str target_population
  +str contact_email
 }
 class GrantDraft {
  +int id
  +str grant_title
  +date deadline
  +str status
  +str goals
  +str budget_summary
  +str problem_statement
  +str planned_activities
  +str evaluation_plan
  +int days_until_deadline
 }
 class ReportingRequirement {
  +int id
  +str title
  +date due_date
  +bool is_complete
  +save()
  +int days_until_due
 }
 class GrantRevision {
  +int id
  +dict snapshot
  +str stack
  +datetime created_at
 }
 class GrantDraftSerializer {
  +update(instance, validated_data)
  +get_open_reporting_count(obj)
 }
 class GrantDraftListCreateView {
  +get_queryset()
 }
 class GrantDraftDetailView {
  +get_queryset()
 }
 class GrantUndoView {
  +post(request, pk)
 }
 class GrantRedoView {
  +post(request, pk)
 }
 class GrantDraftEditor {
  +tuple FIELDS
  +edit(changes)
  +save() GrantSnapshot
  +restore(snapshot)
 }
 class GrantSnapshot {
  <<Memento - frozen>>
  +str grant_title
  +str deadline
  +str status
  +str goals
  +str budget_summary
 }
 class EditHistory {
  <<Caretaker - in memory>>
  -list undo_stack
  -list redo_stack
  +checkpoint()
  +undo() bool
  +redo() bool
 }
 class ReminderService {
  <<Strategy Context - proposed>>
  +describe(title,due,days)
 }
 class DeadlineReminderStrategy {
  <<Strategy - proposed>>
  +describe(title,due,days)*
 }
 class OverdueReminder {
  <<Concrete Strategy>>
 }
 class DueTodayReminder {
  <<Concrete Strategy>>
 }
 class FutureReminder {
  <<Concrete Strategy>>
 }
 class GrantTemplateCreator {
  <<Factory Creator - proposed>>
  +create_template()*
 }
 class NonprofitTemplateCreator {
  <<Concrete Creator>>
 }
 class StudentTemplateCreator {
  <<Concrete Creator>>
 }
 class CommunityTemplateCreator {
  <<Concrete Creator>>
 }
 class GeneralTemplateCreator {
  <<Concrete Creator>>
 }
 class GrantTemplateInfo {
  <<Product>>
  +str organization_type
  +str title_hint
  +str problem_hint
  +str goal_hint
  +as_dict()
 }
 ClientProfile "1" --> "0..*" GrantDraft : has
 GrantDraft "1" *-- "0..*" ReportingRequirement : requirements
 GrantDraft "1" *-- "0..*" GrantRevision : revisions
 GrantDraftSerializer ..> GrantDraft : updates
 GrantDraftSerializer ..> GrantDraftEditor : saves snapshot
 GrantDraftDetailView ..> GrantDraftSerializer
 GrantDraftListCreateView ..> GrantDraftSerializer
 GrantUndoView ..> GrantRevision : pops undo
 GrantRedoView ..> GrantRevision : pops redo
 GrantUndoView ..> GrantDraftEditor : restores
 GrantRedoView ..> GrantDraftEditor : restores
 GrantDraftEditor ..> GrantSnapshot : creates/restores
 EditHistory o-- GrantSnapshot : stores
 EditHistory --> GrantDraftEditor : manages
 ReminderService o-- DeadlineReminderStrategy : selects
 DeadlineReminderStrategy <|-- OverdueReminder
 DeadlineReminderStrategy <|-- DueTodayReminder
 DeadlineReminderStrategy <|-- FutureReminder
 GrantTemplateCreator <|-- NonprofitTemplateCreator
 GrantTemplateCreator <|-- StudentTemplateCreator
 GrantTemplateCreator <|-- CommunityTemplateCreator
 GrantTemplateCreator <|-- GeneralTemplateCreator
 GrantTemplateCreator ..> GrantTemplateInfo : creates
```

**Note:** `GrantSnapshot` actually contains nine fields (`grant_title`, `deadline`, `status`, `problem_statement`, `goals`, `target_population`, `planned_activities`, `budget_summary`, `evaluation_plan`); five are shown to keep the diagram readable. The React `GrantTemplate` component calls `api.js`, which calls the Django endpoints. The existing Django/DRF ORM acts as persistence instead of the RFP's standalone `sqlite3` data-access class. Confirm this adaptation with the instructor.
