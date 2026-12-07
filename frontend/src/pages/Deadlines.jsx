import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, notifyGrantsChanged } from "../api";
import { useClients } from "../ClientContext";
import { GRANT_STATUSES, statusLabel } from "../constants";
import { formatDate, relativeDays, urgencyClass } from "../dates";
import Message from "../components/Message";
import StatusBadge from "../components/StatusBadge";

const RANGE_OPTIONS = [
  { value: "", label: "All upcoming" },
  { value: "7", label: "Next 7 days" },
  { value: "30", label: "Next 30 days" },
  { value: "90", label: "Next 90 days" },
];

// ER1 (TC-26): every upcoming grant deadline in one place, soonest first.
function Deadlines() {
  const { clients, selectedId } = useClients();

  const [grants, setGrants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const [clientFilter, setClientFilter] = useState(() => (selectedId ? String(selectedId) : ""));
  const [range, setRange] = useState("");
  const [includeOverdue, setIncludeOverdue] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.upcomingDeadlines({
        client: clientFilter,
        days: range,
        include_overdue: includeOverdue ? "true" : "",
      });
      setGrants(data);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [clientFilter, range, includeOverdue]);

  useEffect(() => {
    load();
  }, [load]);

  const changeStatus = async (grant, status) => {
    setMessage("");
    try {
      await api.updateGrant(grant.id, { status });
      setMessage(`"${grant.grant_title}" is now ${statusLabel(status)}.`);
      notifyGrantsChanged();
      // Awarded and Declined grants leave this list, so reload it.
      await load();
    } catch (err) {
      setError(`Could not update the status. ${err.message}`);
    }
  };

  const changeDeadline = async (grant, deadline) => {
    if (!deadline || deadline === grant.deadline) return;
    setMessage("");
    try {
      await api.updateGrant(grant.id, { deadline });
      setMessage(`Deadline for "${grant.grant_title}" changed to ${formatDate(deadline)}.`);
      notifyGrantsChanged();
      await load();
    } catch (err) {
      setError(`Could not update the deadline. ${err.message}`);
    }
  };

  const overdueCount = grants.filter((g) => g.days_until_deadline < 0).length;
  const thisWeekCount = grants.filter((g) => g.days_until_deadline >= 0 && g.days_until_deadline <= 7).length;

  return (
    <>
      <section className="page-heading">
        <span className="hero-label">Grant Tracking</span>
        <h1>Upcoming Deadlines</h1>
        <p>
          Every open grant application with a deadline, soonest first. Awarded and declined grants
          are hidden because a decision has already been made.
        </p>
      </section>

      <section className="card" aria-labelledby="deadline-filters-heading">
        <h2 id="deadline-filters-heading" className="visually-hidden">
          Filters
        </h2>

        <div className="filter-bar">
          <div className="form-group compact">
            <label htmlFor="deadline-client">Organization</label>
            <select id="deadline-client" value={clientFilter} onChange={(e) => setClientFilter(e.target.value)}>
              <option value="">All organizations</option>
              {clients.map((client) => (
                <option key={client.id} value={client.id}>
                  {client.organization_name}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group compact">
            <label htmlFor="deadline-range">Time range</label>
            <select id="deadline-range" value={range} onChange={(e) => setRange(e.target.value)}>
              {RANGE_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={includeOverdue}
              onChange={(e) => setIncludeOverdue(e.target.checked)}
            />
            Show overdue
          </label>
        </div>

        <div className="stat-row" aria-live="polite">
          <div className="stat">
            <strong>{grants.length}</strong>
            <span>open deadlines</span>
          </div>
          <div className="stat stat-soon">
            <strong>{thisWeekCount}</strong>
            <span>due in 7 days</span>
          </div>
          <div className="stat stat-overdue">
            <strong>{overdueCount}</strong>
            <span>overdue</span>
          </div>
        </div>

        <Message type="error">{error}</Message>
        <Message>{message}</Message>

        {loading ? (
          <p>Loading deadlines...</p>
        ) : grants.length === 0 ? (
          <div className="empty-state">
            <p>No upcoming deadlines match these filters.</p>
            <p>
              Add a deadline in the <Link to="/">guided grant application</Link>.
            </p>
          </div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <caption className="visually-hidden">Upcoming grant deadlines, soonest first</caption>
              <thead>
                <tr>
                  <th scope="col">Grant</th>
                  <th scope="col">Organization</th>
                  <th scope="col">Deadline</th>
                  <th scope="col">Time left</th>
                  <th scope="col">Status</th>
                </tr>
              </thead>
              <tbody>
                {grants.map((grant) => (
                  <tr key={grant.id} className={urgencyClass(grant.days_until_deadline)}>
                    <th scope="row" data-label="Grant">
                      {grant.grant_title}
                    </th>
                    <td data-label="Organization">{grant.client_name}</td>
                    <td data-label="Deadline">
                      <label className="visually-hidden" htmlFor={`deadline-${grant.id}`}>
                        Deadline for {grant.grant_title}
                      </label>
                      <input
                        key={`${grant.id}-${grant.deadline}`}
                        id={`deadline-${grant.id}`}
                        type="date"
                        className="inline-input"
                        defaultValue={grant.deadline}
                        onBlur={(e) => changeDeadline(grant, e.target.value)}
                      />
                      <span className="date-text">{formatDate(grant.deadline)}</span>
                    </td>
                    <td data-label="Time left">
                      <span className={`pill ${urgencyClass(grant.days_until_deadline)}`}>
                        {relativeDays(grant.days_until_deadline)}
                      </span>
                    </td>
                    <td data-label="Status" className="grantflow-status-cell">
                      <div className="grantflow-status-stack">
                      <StatusBadge status={grant.status} />
                      <label className="visually-hidden" htmlFor={`deadline-status-${grant.id}`}>
                        Status for {grant.grant_title}
                      </label>
                      <select
                        id={`deadline-status-${grant.id}`}
                        className="inline-input"
                        value={grant.status}
                        onChange={(e) => changeStatus(grant, e.target.value)}
                      >
                        {GRANT_STATUSES.map((option) => (
                          <option key={option.value} value={option.value}>
                            {option.label}
                          </option>
                        ))}
                      </select>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}

export default Deadlines;
