
"""Memento pattern for Grant Tracker draft editing."""

from dataclasses import asdict, dataclass
from datetime import date


@dataclass(frozen=True)
class GrantSnapshot:
    """Memento: stores an immutable copy of the grant."""
    grant_title: str
    deadline: str
    status: str
    problem_statement: str
    goals: str
    target_population: str
    planned_activities: str
    budget_summary: str
    evaluation_plan: str
    photo_filenames: tuple[str, ...] = ()


class GrantDraftEditor:
    """Originator: creates and restores grant snapshots."""

    FIELDS = tuple(GrantSnapshot.__dataclass_fields__)

    def __init__(self, title="", goals="", budget="", **fields):
        self.grant_title = title
        self.deadline = ""
        self.status = "drafting"
        self.problem_statement = ""
        self.goals = goals
        self.target_population = ""
        self.planned_activities = ""
        self.budget_summary = budget
        self.evaluation_plan = ""
        self.photo_filenames = ()

        self.edit(**fields)

    # Aliases preserve compatibility with our first four tests.
    @property
    def title(self):
        return self.grant_title

    @property
    def budget(self):
        return self.budget_summary

    def edit(self, title=None, goals=None, budget=None, **changes):
        if title is not None:
            changes["grant_title"] = title
        if goals is not None:
            changes["goals"] = goals
        if budget is not None:
            changes["budget_summary"] = budget

        for field, value in changes.items():
            if field not in self.FIELDS:
                raise ValueError(f"Unknown grant field: {field}")
            if field == "photo_filenames":
                value = tuple(value)
            setattr(self, field, value)

    @classmethod
    def serialize_grant(cls, grant):
        """Capture a draft in the existing GrantRevision JSON format."""
        values = {field: getattr(grant, field) for field in cls.FIELDS}
        values["deadline"] = grant.deadline.isoformat() if grant.deadline else ""
        return asdict(cls(**values).save())

    @classmethod
    def restore_grant(cls, grant, payload):
        """Apply a stored revision, including older snapshots without photos."""
        editor = cls()
        editor.restore(GrantSnapshot(**payload))
        for field in cls.FIELDS:
            value = getattr(editor, field)
            if field == "deadline":
                value = date.fromisoformat(value) if value else None
            elif field == "photo_filenames":
                value = list(value)
            setattr(grant, field, value)

    def save(self):
        """Capture all editable fields, including photo filenames."""
        return GrantSnapshot(
            **{field: getattr(self, field) for field in self.FIELDS}
        )

    def restore(self, snapshot):
        """Restore the exact saved values."""
        if not isinstance(snapshot, GrantSnapshot):
            raise TypeError("Expected a GrantSnapshot")

        for field in self.FIELDS:
            value = getattr(snapshot, field)
            if field == "photo_filenames":
                value = tuple(value)
            setattr(self, field, value)


class EditHistory:
    """Caretaker: stores snapshots without inspecting their contents."""

    def __init__(self, editor, limit=20):
        if limit < 1:
            raise ValueError("History limit must be positive")
        self.editor = editor
        self.limit = limit
        self.undo_stack = []
        self.redo_stack = []

    def checkpoint(self):
        self.undo_stack.append(self.editor.save())
        self.undo_stack = self.undo_stack[-self.limit:]
        self.redo_stack.clear()

    def undo(self):
        if not self.undo_stack:
            return False

        self.redo_stack.append(self.editor.save())
        self.editor.restore(self.undo_stack.pop())
        return True

    def redo(self):
        if not self.redo_stack:
            return False

        self.undo_stack.append(self.editor.save())
        self.undo_stack = self.undo_stack[-self.limit:]
        self.editor.restore(self.redo_stack.pop())
        return True
