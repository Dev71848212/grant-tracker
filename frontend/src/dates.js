// Deadlines come from the API as "YYYY-MM-DD". new Date("2027-01-05") is read
// as UTC midnight, which shows the previous day in Detroit. These helpers keep
// dates in local time so the displayed date always matches the saved one.

export function parseLocalDate(isoDate) {
  if (!isoDate) return null;
  const [year, month, day] = isoDate.split("-").map(Number);
  return new Date(year, month - 1, day);
}

export function formatDate(isoDate) {
  const date = parseLocalDate(isoDate);
  if (!date) return "No deadline";
  return date.toLocaleDateString(undefined, {
    weekday: "short",
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

export function relativeDays(days) {
  if (days === null || days === undefined) return "";
  if (days === 0) return "Due today";
  if (days === 1) return "Due tomorrow";
  if (days > 1) return `Due in ${days} days`;
  if (days === -1) return "1 day overdue";
  return `${Math.abs(days)} days overdue`;
}

export function urgencyClass(days) {
  if (days === null || days === undefined) return "";
  if (days < 0) return "urgency-overdue";
  if (days <= 7) return "urgency-soon";
  return "urgency-later";
}
