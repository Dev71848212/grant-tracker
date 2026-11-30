import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useClients } from "../ClientContext";
import { formatDate, relativeDays, urgencyClass } from "../dates";
import Message from "../components/Message";

const EMPTY_FORM = { grant: "", title: "", description: "", due_date: "" };

// IR7, ER2, ER3, ER4 (TC-24, TC-27, TC-28, TC-29): post-award reporting.
function Reporting() {
  const { clients, selectedId } = useClients();

  const [clientFilter, setClientFilter] = useState(() => (selectedId ? String(selectedId) : ""));
  const [showCompleted, setShowCompleted] = useState(false);

  const [awardedGrants, setAwardedGrants] = useState([]);
  const [requirements, setRequirements] = useState([]);
  const [loading, setLoading] = useState(true);

  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [grants, items] = await Promise.all([
        api.listGrants({ status: "awarded", client: clientFilter }),
        api.listRequirements({ client: clientFilter }),
      ]);
      setAwardedGrants(grants);
      setRequirements(items);
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [clientFilter]);

  useEffect(() => {
    load();
  }, [load]);

  // Keep the selected grant valid when the organization filter changes.
  useEffect(() => {
    setForm((current) =>
      awardedGrants.some((g) => String(g.id) === current.grant)
        ? current
        : { ...current, grant: awardedGrants.length === 1 ? String(awardedGrants[0].id) : "" },
    );
  }, [awardedGrants]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setError("");
    setMessage("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError("");
    setMessage("");
    try {
      const created = await api.createRequirement({ ...form, grant: Number(form.grant) });
      setMessage(`Added "${created.title}", due ${formatDate(created.due_date)}.`);
      setForm({ ...EMPTY_FORM, grant: form.grant });
      await load();
    } catch (err) {
      setError(`Could not save the reporting requirement. ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  const setComplete = async (requirement, isComplete) => {
    setError("");
    setMessage("");
    try {
      const updated = await api.setRequirementComplete(requirement.id, isComplete);
      setRequirements((items) => items.map((item) => (item.id === updated.id ? updated : item)));
      setMessage(
        isComplete ? `Marked "${requirement.title}" as complete.` : `Reopened "${requirement.title}".`,
      );
    } catch (err) {
      setError(`Could not update the requirement. ${err.message}`);
    }
  };

  const changeDueDate = async (requirement, dueDate) => {
    if (!dueDate || dueDate === requirement.due_date) return;
    setError("");
    setMessage("");
    try {
      const updated = await api.updateRequirement(requirement.id, { due_date: dueDate });
      setRequirements((items) =>
        [...items.map((item) => (item.id === updated.id ? updated : item))].sort(
          (a, b) => Number(a.is_complete) - Number(b.is_complete) || a.due_date.localeCompare(b.due_date),
        ),
      );
      setMessage(`Due date for "${requirement.title}" changed to ${formatDate(dueDate)}.`);
    } catch (err) {
      setError(`Could not change the due date. ${err.message}`);
    }
  };

  const removeRequirement = async (requirement) => {
    if (!window.confirm(`Delete "${requirement.title}"? This cannot be undone.`)) return;
    try {
      await api.deleteRequirement(requirement.id);
      setRequirements((items) => items.filter((item) => item.id !== requirement.id));
      setMessage(`Deleted "${requirement.title}".`);
    } catch (err) {
      setError(`Could not delete the requirement. ${err.message}`);
    }
  };

  const outstanding = requirements.filter((item) => !item.is_complete);
  const completed = requirements.filter((item) => item.is_complete);
  const overdue = outstanding.filter((item) => item.is_overdue).length;

  const renderRow = (item) => (
    <tr key={item.id} className={item.is_complete ? "row-complete" : urgencyClass(item.days_until_due)}>
      <th scope="row" data-label="Requirement">
        {item.title}
        {item.description && <span className="row-description">{item.description}</span>}
      </th>
      <td data-label="Grant">
        {item.grant_title}
        <span className="row-description">{item.client_name}</span>
      </td>
      <td data-label="Due date">
        <label className="visually-hidden" htmlFor={`due-${item.id}`}>
          Due date for {item.title}
        </label>
        <input
          key={`${item.id}-${item.due_date}`}
          id={`due-${item.id}`}
          type="date"
          className="inline-input"
          defaultValue={item.due_date}
          disabled={item.is_complete}
          onBlur={(e) => changeDueDate(item, e.target.value)}
        />
        <span className="date-text">{formatDate(item.due_date)}</span>
      </td>
      <td data-label="Status">
        {item.is_complete ? (
          <span className="pill pill-complete">Complete</span>
        ) : (
          <span className={`pill ${urgencyClass(item.days_until_due)}`}>{relativeDays(item.days_until_due)}</span>
        )}
      </td>
      <td data-label="Actions" className="row-actions">
        {item.is_complete ? (
          <button type="button" className="secondary-btn small" onClick={() => setComplete(item, false)}>
            Reopen
          </button>
        ) : (
          <button
            type="button"
            className="primary-btn small"
            onClick={() => setComplete(item, true)}
            aria-label={`Mark ${item.title} complete`}
          >
            Mark complete
          </button>
        )}
        <button
          type="button"
          className="link-btn danger"
          onClick={() => removeRequirement(item)}
          aria-label={`Delete ${item.title}`}
        >
          Delete
        </button>
      </td>
    </tr>
  );

  const renderTable = (items, caption) => (
    <div className="table-wrap">
      <table className="data-table">
        <caption className="visually-hidden">{caption}</caption>
        <thead>
          <tr>
            <th scope="col">Requirement</th>
            <th scope="col">Grant</th>
            <th scope="col">Due date</th>
            <th scope="col">Status</th>
            <th scope="col">Actions</th>
          </tr>
        </thead>
        <tbody>{items.map(renderRow)}</tbody>
      </table>
    </div>
  );

  return (
    <>
      <section className="page-heading">
        <span className="hero-label">Reporting &amp; Compliance</span>
        <h1>Reporting Requirements</h1>
        <p>Track the reports and obligations attached to awarded grants so nothing is submitted late.</p>
      </section>

      <section className="card" aria-labelledby="add-requirement-heading">
        <div className="card-heading">
          <div>
            <h2 id="add-requirement-heading">Add a Reporting Requirement</h2>
            <div className="gold-line"></div>
            <p>Requirements can be added to grants with the status Awarded.</p>
          </div>
        </div>

        <div className="filter-bar">
          <div className="form-group compact">
            <label htmlFor="reporting-client">Organization</label>
            <select id="reporting-client" value={clientFilter} onChange={(e) => setClientFilter(e.target.value)}>
              <option value="">All organizations</option>
              {clients.map((client) => (
                <option key={client.id} value={client.id}>
                  {client.organization_name}
                </option>
              ))}
            </select>
          </div>
        </div>

        {!loading && awardedGrants.length === 0 ? (
          <div className="empty-state">
            <p>No awarded grants yet.</p>
            <p>
              Change a grant's status to Awarded on the <Link to="/">Applications</Link> or{" "}
              <Link to="/deadlines">Deadlines</Link> page to add reporting requirements.
            </p>
          </div>
        ) : (
          <form onSubmit={handleSubmit}>
            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="grant">Awarded grant</label>
                <select id="grant" name="grant" value={form.grant} onChange={handleChange} required>
                  <option value="">Select a grant</option>
                  {awardedGrants.map((grant) => (
                    <option key={grant.id} value={grant.id}>
                      {grant.grant_title} — {grant.client_name}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="due_date">Due date</label>
                <input id="due_date" name="due_date" type="date" value={form.due_date} onChange={handleChange} required />
              </div>

              <div className="form-group full-width">
                <label htmlFor="title">Requirement</label>
                <input
                  id="title"
                  name="title"
                  type="text"
                  maxLength={200}
                  placeholder="Example: Quarterly progress report"
                  value={form.title}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="form-group full-width">
                <label htmlFor="description">Details (optional)</label>
                <textarea
                  id="description"
                  name="description"
                  rows="3"
                  placeholder="What needs to be included or submitted?"
                  value={form.description}
                  onChange={handleChange}
                />
              </div>
            </div>

            <div className="button-row">
              <button type="submit" className="primary-btn" disabled={saving}>
                {saving ? "Saving..." : "Add Requirement"}
              </button>
            </div>
          </form>
        )}

        <Message type="error">{error}</Message>
        <Message>{message}</Message>
      </section>

      <section className="card" aria-labelledby="outstanding-heading">
        <div className="card-heading">
          <div>
            <h2 id="outstanding-heading">Outstanding Requirements</h2>
            <div className="gold-line"></div>
            <p aria-live="polite">
              {outstanding.length} incomplete{overdue > 0 ? `, ${overdue} overdue` : ""}.
            </p>
          </div>
        </div>

        {loading ? (
          <p>Loading requirements...</p>
        ) : outstanding.length === 0 ? (
          <p className="empty-state">All reporting requirements are complete.</p>
        ) : (
          renderTable(outstanding, "Incomplete reporting requirements, soonest due first")
        )}

        <div className="button-row">
          <button
            type="button"
            className="secondary-btn"
            aria-expanded={showCompleted}
            aria-controls="completed-requirements"
            onClick={() => setShowCompleted((value) => !value)}
          >
            {showCompleted ? "Hide completed" : `Show completed (${completed.length})`}
          </button>
        </div>

        {showCompleted && (
          <div id="completed-requirements">
            {completed.length === 0 ? (
              <p>No completed requirements yet.</p>
            ) : (
              renderTable(completed, "Completed reporting requirements")
            )}
          </div>
        )}
      </section>
    </>
  );
}

export default Reporting;
