"""Tests for the Grant Tracker Memento pattern."""

from dataclasses import FrozenInstanceError
from django.test import SimpleTestCase

from clients.grant_memento import (
    GrantDraftEditor,
    EditHistory,
)


class GrantMementoTests(SimpleTestCase):

    def setUp(self):
        self.editor = GrantDraftEditor(
            title="Community Grant",
            goals="Help local families",
            budget="$5,000",
        )
        self.history = EditHistory(self.editor)

    def test_undo_restores_original_values(self):
        self.history.checkpoint()
        self.editor.edit(budget="$8,000")

        self.assertTrue(self.history.undo())
        self.assertEqual(self.editor.budget, "$5,000")

    def test_redo_restores_edited_values(self):
        self.history.checkpoint()
        self.editor.edit(goals="Help 100 families")

        self.history.undo()
        self.assertTrue(self.history.redo())

        self.assertEqual(
            self.editor.goals,
            "Help 100 families",
        )

    def test_snapshot_cannot_be_changed(self):
        snapshot = self.editor.save()

        with self.assertRaises(FrozenInstanceError):
            snapshot.budget = "$20,000"

    def test_new_edit_clears_redo_history(self):
        self.history.checkpoint()
        self.editor.edit(budget="$8,000")
        self.history.undo()

        self.history.checkpoint()
        self.editor.edit(budget="$9,000")

        self.assertFalse(self.history.redo())
        self.assertEqual(self.editor.budget, "$9,000")

    def test_all_nine_fields_restore(self):
        original = {
            "grant_title": "Community Grant",
            "deadline": "2026-12-20",
            "status": "drafting",
            "problem_statement": "Families need support",
            "goals": "Help 50 families",
            "target_population": "Local families",
            "planned_activities": "Community workshops",
            "budget_summary": "$5,000",
            "evaluation_plan": "Track participation",
        }

        editor = GrantDraftEditor(**original)
        history = EditHistory(editor)
        history.checkpoint()

        editor.edit(**{
            field: "changed"
            for field in original
        })

        self.assertTrue(history.undo())

        for field, expected in original.items():
            self.assertEqual(
                getattr(editor, field),
                expected,
            )
