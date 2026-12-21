export const ORGANIZATION_TYPES = [
  { value: "nonprofit", label: "Nonprofit" },
  { value: "community", label: "Community Organization" },
  { value: "student", label: "Student Organization" },
  { value: "education", label: "Education Program" },
  { value: "youth", label: "Youth Program" },
  { value: "other", label: "Other" },
];

export const ORGANIZATION_GUIDANCE = {
  nonprofit:
    "Explain how your nonprofit's mission supports the proposed project and benefits the community.",
  community:
    "Describe the community need, the residents you serve, and how the project will benefit them.",
  student:
    "Explain how students will participate and what educational or leadership outcomes you expect.",
  education:
    "Describe the educational need and how you will measure improvements in learning.",
  youth:
    "Explain how the project will support young people and what positive outcomes you expect.",
  other:
    "Describe your organization's purpose, the people it serves, and why the project is important.",
};

export const GRANT_STATUSES = [
  { value: "researching", label: "Researching" },
  { value: "drafting", label: "Drafting" },
  { value: "submitted", label: "Submitted" },
  { value: "under_review", label: "Under Review" },
  { value: "awarded", label: "Awarded" },
  { value: "declined", label: "Declined" },
];

// Statuses an administrator controls. The API refuses changes to these grants.
export const LOCKED_STATUSES = ["escalated", "resolved"];

export const organizationLabel = (value) =>
  ORGANIZATION_TYPES.find((type) => type.value === value)?.label || "Other";

export const statusLabel = (value) =>
  GRANT_STATUSES.find((status) => status.value === value)?.label ||
  ({ escalated: "Escalated", resolved: "Resolved" }[value] || value);
