import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { api, GRANTS_CHANGED_EVENT } from "../api";
import { formatDate } from "../dates";

const DISMISS_KEY = "dismissedReminders";

function readDismissed() {
  try {
    return JSON.parse(sessionStorage.getItem(DISMISS_KEY) || "[]");
  } catch {
    return [];
  }
}

// TC-52: shows grants due within 7 days whenever the user opens the tracker.
// Dismissing hides the reminders for the rest of the browser session only.
function ReminderBanner() {
  const location = useLocation();
  const [reminders, setReminders] = useState([]);
  const [dismissed, setDismissed] = useState(readDismissed);

  // Re-check on navigation and whenever a grant changes anywhere in the app.
  useEffect(() => {
    let active = true;
    const load = () =>
      api
        .reminders()
        .then((data) => active && setReminders(data.reminders))
        .catch(() => active && setReminders([]));
    load();
    window.addEventListener(GRANTS_CHANGED_EVENT, load);
    return () => {
      active = false;
      window.removeEventListener(GRANTS_CHANGED_EVENT, load);
    };
  }, [location.pathname]);

  const visible = reminders.filter(
    (reminder) => !dismissed.includes(`${reminder.grant}:${reminder.deadline}`),
  );
  if (visible.length === 0) return null;

  const dismissAll = () => {
    const keys = [...dismissed, ...visible.map((r) => `${r.grant}:${r.deadline}`)];
    setDismissed(keys);
    try {
      sessionStorage.setItem(DISMISS_KEY, JSON.stringify(keys));
    } catch {
      // Ignore storage errors; the banner is simply hidden until reload.
    }
  };

  return (
    <section className="reminder-banner" aria-labelledby="reminder-heading">
      <div className="reminder-banner-header">
        <h2 id="reminder-heading">
          {visible.length === 1
            ? "1 grant deadline in the next 7 days"
            : `${visible.length} grant deadlines in the next 7 days`}
        </h2>
        <button type="button" className="link-btn" onClick={dismissAll}>
          Dismiss
        </button>
      </div>

      <ul className="reminder-list">
        {visible.map((reminder) => (
          <li key={reminder.grant} className={`reminder-item reminder-${reminder.level}`}>
            <strong>{reminder.grant_title}</strong>
            <span>
              {reminder.client_name} · {formatDate(reminder.deadline)} ·{" "}
              {reminder.days_until_deadline < 0
                ? `${Math.abs(reminder.days_until_deadline)} day(s) overdue`
                : reminder.days_until_deadline === 0
                  ? "due today"
                  : `${reminder.days_until_deadline} day(s) left`}
            </span>
          </li>
        ))}
      </ul>

      {location.pathname !== "/deadlines" && (
        <Link to="/deadlines" className="reminder-link">
          View all deadlines →
        </Link>
      )}
    </section>
  );
}

export default ReminderBanner;
