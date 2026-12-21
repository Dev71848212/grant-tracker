"""Factory Method pattern: organization-specific starting grant templates."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class GrantTemplateInfo:
    """Value object with the suggested headings for a grant application."""

    organization_type: str
    title_hint: str
    problem_hint: str
    goal_hint: str
    evaluation_hint: str

    def as_dict(self) -> dict[str, str]:
        """Convert template information into a response-friendly dictionary."""
        return {
            "organization_type": self.organization_type,
            "title_hint": self.title_hint,
            "problem_hint": self.problem_hint,
            "goal_hint": self.goal_hint,
            "evaluation_hint": self.evaluation_hint,
        }


class GrantTemplateCreator(ABC):
    """Creator defining the factory method for a specific template."""

    @abstractmethod
    def create_template(self) -> GrantTemplateInfo:
        """Build organization-specific guidance."""


class NonprofitTemplateCreator(GrantTemplateCreator):
    """Concrete creator for nonprofit grants."""

    def create_template(self) -> GrantTemplateInfo:
        return GrantTemplateInfo(
            "nonprofit", "Name the funded program", "Describe the community need",
            "Describe who the program will help", "Explain how outcomes will be measured",
        )


class StudentTemplateCreator(GrantTemplateCreator):
    """Concrete creator for student-organization grants."""

    def create_template(self) -> GrantTemplateInfo:
        return GrantTemplateInfo(
            "student", "Name the student initiative", "Describe the campus need",
            "Describe benefits for students", "Explain how student participation will be tracked",
        )


class CommunityTemplateCreator(GrantTemplateCreator):
    """Concrete creator for community organizations."""

    def create_template(self) -> GrantTemplateInfo:
        return GrantTemplateInfo(
            "community", "Name the community project", "Describe a neighborhood challenge",
            "Describe the community benefit", "Explain how community impact will be measured",
        )


class GeneralTemplateCreator(GrantTemplateCreator):
    """Concrete creator for other supported organization types."""

    def __init__(self, organization_type: str):
        self.organization_type = organization_type

    def create_template(self) -> GrantTemplateInfo:
        return GrantTemplateInfo(
            self.organization_type, "Name the project", "Explain the problem to address",
            "Describe project goals", "Explain how success will be measured",
        )


def get_template_creator(organization_type: str) -> GrantTemplateCreator:
    """Choose a concrete factory creator for the organization's form type."""
    creators = {
        "nonprofit": NonprofitTemplateCreator,
        "student": StudentTemplateCreator,
        "community": CommunityTemplateCreator,
    }
    if organization_type not in {"nonprofit", "student", "community", "education", "youth", "other"}:
        raise ValueError("Unsupported organization type")
    creator = creators.get(organization_type)
    return creator() if creator else GeneralTemplateCreator(organization_type)
