"""Strategy pattern: choose deadline reminder behavior without a long conditional chain."""
from abc import ABC, abstractmethod
from datetime import date


class DeadlineReminderStrategy(ABC):
    """Strategy interface for building a reminder message and severity."""

    @abstractmethod
    def describe(self, title: str, due: date, days: int) -> tuple[str, str]:
        """Return (severity, message) for a grant deadline."""


class OverdueReminder(DeadlineReminderStrategy):
    """Concrete strategy for missed deadlines."""

    def describe(self, title: str, due: date, days: int) -> tuple[str, str]:
        return "overdue", f"{title} was due {abs(days)} day(s) ago ({due:%b %d, %Y})."


class DueTodayReminder(DeadlineReminderStrategy):
    """Concrete strategy for a deadline due today."""

    def describe(self, title: str, due: date, days: int) -> tuple[str, str]:
        return "urgent", f"{title} is due today ({due:%b %d, %Y})."


class FutureReminder(DeadlineReminderStrategy):
    """Concrete strategy for an upcoming future deadline."""

    def describe(self, title: str, due: date, days: int) -> tuple[str, str]:
        severity = "urgent" if days <= 2 else "upcoming"
        return severity, f"{title} is due in {days} day(s) ({due:%b %d, %Y})."


class ReminderService:
    """Context that selects and runs the relevant reminder strategy."""

    @staticmethod
    def for_days(days: int) -> DeadlineReminderStrategy:
        """Select a strategy based on days until the deadline."""
        if days < 0:
            return OverdueReminder()
        if days == 0:
            return DueTodayReminder()
        return FutureReminder()

    def describe(self, title: str, due: date, days: int) -> tuple[str, str]:
        """Delegate reminder formatting to the chosen strategy."""
        return self.for_days(days).describe(title, due, days)
