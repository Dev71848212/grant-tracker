"""Database-backed caretaker for a single grant draft."""

from django.db import transaction

from .grant_memento import GrantDraftEditor


class PersistentEditHistory:
    LIMIT = 20

    def __init__(self, grant):
        self.grant = grant

    def _stack(self, name):
        return self.grant.revisions.filter(stack=name).order_by("-created_at", "-id")

    def _trim(self, name):
        stack = self._stack(name)
        overflow = stack.values_list("pk", flat=True)[self.LIMIT:]
        stack.filter(pk__in=overflow).delete()

    def _push(self, name):
        self.grant.revisions.create(
            stack=name, snapshot=GrantDraftEditor.serialize_grant(self.grant)
        )
        self._trim(name)

    @transaction.atomic
    def checkpoint(self):
        self._stack("redo").delete()
        self._push("undo")

    def undo(self):
        return self._move("undo", "redo")

    def redo(self):
        return self._move("redo", "undo")

    @transaction.atomic
    def _move(self, source, destination):
        # Older databases may already have more than LIMIT entries.
        self._trim(source)
        revision = self._stack(source).first()
        if revision is None:
            return False

        self._push(destination)
        GrantDraftEditor.restore_grant(self.grant, revision.snapshot)
        self.grant.save()
        revision.delete()
        return True
