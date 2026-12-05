"""Memento pattern for editing Grant Tracker drafts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GrantSnapshot:
    """Memento: an immutable copy of a grant draft."""
    title: str
    goals: str
    budget: str


class GrantDraftEditor:
    """Originator: edits grant data and creates snapshots."""

    def __init__(self, title="", goals="", budget=""):
        self.title = title
        self.goals = goals
        self.budget = budget

    def edit(self, title=None, goals=None, budget=None):
        """Update only the fields provided."""
        if title is not None:
            self.title = title
        if goals is not None:
            self.goals = goals
        if budget is not None:
            self.budget = budget

    def save(self):
        """Create a snapshot of the current draft."""
        return GrantSnapshot(
            self.title, self.goals, self.budget
        )

    def restore(self, snapshot):
        """Restore the draft from an earlier snapshot."""
        self.title = snapshot.title
        self.goals = snapshot.goals
        self.budget = snapshot.budget


class EditHistory:
    """Caretaker: stores snapshots for undo and redo."""

    def __init__(self, editor, limit=20):
        self.editor = editor
        self.limit = limit
        self.undo_stack = []
        self.redo_stack = []

    def checkpoint(self):
        """Remember the state before making a change."""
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
        self.editor.restore(self.redo_stack.pop())
        return True
