import { useCallback, useEffect, useRef, useState } from "react";
import { api, notifyGrantsChanged } from "./api";
import { GRANT_STATUSES, LOCKED_STATUSES, ORGANIZATION_GUIDANCE, organizationLabel, statusLabel } from "./constants";
import { formatDate, relativeDays, urgencyClass } from "./dates";
import Message from "./components/Message";
import StatusBadge from "./components/StatusBadge";

const TOTAL_STEPS = 4;

const EMPTY_GRANT = {
  grant_title: "",
  deadline: "",
  status: "drafting",
  problem_statement: "",
  goals: "",
  target_population: "",
  planned_activities: "",
  budget_summary: "",
  evaluation_plan: "",
  photo_filenames: "", // one filename per line while editing
};

// Required fields per step, with the message shown when one is empty.
const STEP_REQUIREMENTS = {
  1: [["grant_title", "Please enter a grant title."]],
  2: [
    ["problem_statement", "Please enter a problem statement."],
    ["goals", "Please enter the project goals."],
    ["target_population", "Please enter the target population."],
  ],
  3: [
    ["planned_activities", "Please enter the planned activities."],
    ["budget_summary", "Please enter a budget summary."],
    ["evaluation_plan", "Please enter an evaluation plan."],
  ],
};

const STEP_TITLES = {
  1: "Grant Information",
  2: "Project Need and Goals",
  3: "Project Plan",
  4: "Review Your Application",
};

function toForm(draft) {
  const form = Object.fromEntries(
    Object.keys(EMPTY_GRANT).map((key) => [key, draft[key] ?? EMPTY_GRANT[key]]),
  );
  return { ...form, photo_filenames: (draft.photo_filenames || []).join("\n") };
}

// The form edits photo filenames as lines of text; the API stores an ordered list.
function parsePhotoFilenames(text) {
  return text.split("\n").map((name) => name.trim()).filter(Boolean);
}

function GrantTemplate({ organizationType = "nonprofit", clientId }) {
  const [step, setStep] = useState(1);
  const [error, setError] = useState("");
  const [invalidField, setInvalidField] = useState("");
  const [statusMessage, setStatusMessage] = useState("");
  const [saving, setSaving] = useState(false);
  const [exporting, setExporting] = useState(false);

  const [savedDrafts, setSavedDrafts] = useState([]);
  const [draftsLoading, setDraftsLoading] = useState(true);
  const [editingId, setEditingId] = useState(null);
  const [grantData, setGrantData] = useState(EMPTY_GRANT);

  const stepHeadingRef = useRef(null);
  const previousStep = useRef(step);

  const loadDrafts = useCallback(async () => {
    try {
      // The backend filters by client, so only this organization's drafts are sent.
      setSavedDrafts(await api.listGrants({ client: clientId }));
    } catch (err) {
      setError(err.message);
    } finally {
      setDraftsLoading(false);
    }
  }, [clientId]);

  useEffect(() => {
    loadDrafts();
  }, [loadDrafts]);

  // Move keyboard and screen-reader focus to the new step's heading (NFR4).
  // Only on an actual step change, not on first render.
  useEffect(() => {
    if (previousStep.current === step) return;
    previousStep.current = step;
    stepHeadingRef.current?.focus();
  }, [step]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setGrantData((previous) => ({ ...previous, [name]: value }));
    setError("");
    setInvalidField("");
    setStatusMessage("");
  };

  const validateStep = () => {
    for (const [field, message] of STEP_REQUIREMENTS[step] || []) {
      if (!String(grantData[field]).trim()) return [field, message];
    }
    return null;
  };

  const handleNext = () => {
    const problem = validateStep();
    if (problem) {
      setInvalidField(problem[0]);
      setError(problem[1]);
      document.getElementById(problem[0])?.focus();
      return;
    }
    setError("");
    setInvalidField("");
    setStep((previous) => Math.min(previous + 1, TOTAL_STEPS));
  };

  const handleBack = () => {
    setError("");
    setInvalidField("");
    setStatusMessage("");
    setStep((previous) => Math.max(previous - 1, 1));
  };

  const handleSave = async () => {
    setError("");
    setStatusMessage("");
    setSaving(true);

    const payload = {
      ...grantData,
      deadline: grantData.deadline || null,
      photo_filenames: parsePhotoFilenames(grantData.photo_filenames),
      client: clientId,
    };

    try {
      if (editingId) {
        await api.replaceGrant(editingId, payload);
        setStatusMessage("Grant draft updated successfully!");
      } else {
        const created = await api.createGrant(payload);
        // Later saves update this draft instead of creating a duplicate (IR4).
        setEditingId(created.id);
        setStatusMessage("Grant draft saved successfully!");
      }
      notifyGrantsChanged();
      await loadDrafts();
    } catch (err) {
      setError(
        `${editingId ? "Could not update the grant draft." : "Could not save the grant draft."} ${err.message}`,
      );
    } finally {
      setSaving(false);
    }
  };

  const handleExport = async () => {
    setError("");
    setStatusMessage("");
    setExporting(true);
    try {
      const exported = await api.exportGrants(clientId);
      const file = new Blob([JSON.stringify(exported, null, 2)], { type: "application/json" });
      const downloadUrl = URL.createObjectURL(file);
      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = `grant-tracker-client-${clientId}.json`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);
      setStatusMessage(`Exported ${exported.count} grant record(s) as JSON.`);
    } catch (err) {
      setError(`Could not export grants. ${err.message}`);
    } finally {
      setExporting(false);
    }
  };

  const handleEscalate = async (draft) => {
    setError("");
    setStatusMessage("");
    setSaving(true);
    try {
      await api.escalateGrant(draft.id);
      await loadDrafts();
      notifyGrantsChanged();
      setStatusMessage(`"${draft.grant_title}" escalated for administrator review.`);
    } catch (err) {
      setError(`Could not escalate grant. ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  const handleUndoRedo = async (draft, action) => {
    setError("");
    setStatusMessage("");
    setSaving(true);
    try {
      const updated = action === "undo"
        ? await api.undoGrant(draft.id)
        : await api.redoGrant(draft.id);

      if (editingId === draft.id) {
        setGrantData(toForm(updated));
      }

      await loadDrafts();
      notifyGrantsChanged();
      setStatusMessage(`"${updated.grant_title}" ${action} successful!`);
    } catch (err) {
      setError(`Could not ${action} grant. ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  const handleEdit = (draft) => {
    setEditingId(draft.id);
    setGrantData(toForm(draft));
    setStep(1);
    setError("");
    setInvalidField("");
    setStatusMessage("");
    document.getElementById("grant-wizard")?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const handleStartOver = () => {
    setStep(1);
    setError("");
    setInvalidField("");
    setStatusMessage("");
    setEditingId(null);
    setGrantData(EMPTY_GRANT);
  };

  // Quick status change from a saved draft card (IR6 / TC-23).
  const handleStatusChange = async (draft, newStatus) => {
    setError("");
    setStatusMessage("");
    try {
      const updated = await api.updateGrant(draft.id, { status: newStatus });
      setSavedDrafts((drafts) => drafts.map((d) => (d.id === updated.id ? updated : d)));
      if (editingId === draft.id) {
        setGrantData((current) => ({ ...current, status: updated.status }));
      }
      setStatusMessage(`"${draft.grant_title}" is now ${statusLabel(updated.status)}.`);
      notifyGrantsChanged();
    } catch (err) {
      setError(`Could not update the status. ${err.message}`);
    }
  };

  const guidance = ORGANIZATION_GUIDANCE[organizationType] || ORGANIZATION_GUIDANCE.other;
  const organizationName = organizationLabel(organizationType);

  const fieldA11y = (name) => ({
    id: name,
    name,
    value: grantData[name],
    onChange: handleChange,
    "aria-invalid": invalidField === name ? "true" : undefined,
    "aria-describedby": invalidField === name ? "grant-step-error" : undefined,
  });

  const reviewItems = [
    ["Organization Type", organizationName],
    ["Grant Title", grantData.grant_title],
    ["Deadline", grantData.deadline ? formatDate(grantData.deadline) : "Not set"],
    ["Application Status", statusLabel(grantData.status)],
    ["Problem Statement", grantData.problem_statement],
    ["Goals", grantData.goals],
    ["Target Population", grantData.target_population],
    ["Planned Activities", grantData.planned_activities],
    ["Budget Summary", grantData.budget_summary],
    ["Evaluation Plan", grantData.evaluation_plan],
    ["Photos", parsePhotoFilenames(grantData.photo_filenames).join(", ") || "None"],
  ];

  return (
    <section id="grant-wizard" className="grant-wizard" aria-labelledby="wizard-heading">
      <div className="wizard-header">
        <h2 id="wizard-heading">Guided Grant Application</h2>
        <span className="organization-badge">{organizationName}</span>
      </div>

      {editingId && <div className="editing-banner">Editing Draft #{editingId}</div>}

      <div className="progress-container">
        <div className="step-label" id="step-label">
          Step {step} of {TOTAL_STEPS}: {STEP_TITLES[step]}
        </div>
        <div
          className="progress-track"
          role="progressbar"
          aria-labelledby="step-label"
          aria-valuemin={1}
          aria-valuemax={TOTAL_STEPS}
          aria-valuenow={step}
        >
          <div className="progress-fill" style={{ width: `${(step / TOTAL_STEPS) * 100}%` }} />
        </div>
      </div>

      <div className="wizard-panel">
        <h3 ref={stepHeadingRef} tabIndex="-1">
          {STEP_TITLES[step]}
        </h3>

        {step === 1 && (
          <>
            <div className="guidance-box">{guidance}</div>

            <div className="form-group">
              <label htmlFor="grant_title">
                Grant Title <span className="required-mark">(required)</span>
              </label>
              <input type="text" placeholder="Enter the grant title" maxLength={200} {...fieldA11y("grant_title")} />
            </div>

            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="deadline">Application Deadline</label>
                <input type="date" {...fieldA11y("deadline")} aria-describedby="deadline-hint" />
                <span id="deadline-hint" className="field-hint">
                  Optional. Grants due within 7 days appear as reminders.
                </span>
              </div>

              <div className="form-group">
                <label htmlFor="status">Application Status</label>
                <select {...fieldA11y("status")}>
                  {GRANT_STATUSES.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </>
        )}

        {step === 2 && (
          <>
            <div className="form-group">
              <label htmlFor="problem_statement">Problem Statement</label>
              <textarea
                placeholder="What problem or need will this project address?"
                rows="5"
                {...fieldA11y("problem_statement")}
              />
            </div>

            <div className="form-group">
              <label htmlFor="goals">Project Goals</label>
              <textarea placeholder="What are the main goals of the project?" rows="5" {...fieldA11y("goals")} />
            </div>

            <div className="form-group">
              <label htmlFor="target_population">Target Population</label>
              <textarea
                placeholder="Who will benefit from this project?"
                rows="4"
                {...fieldA11y("target_population")}
              />
            </div>
          </>
        )}

        {step === 3 && (
          <>
            <div className="form-group">
              <label htmlFor="planned_activities">Planned Activities</label>
              <textarea
                placeholder="Describe the main activities of the project."
                rows="5"
                {...fieldA11y("planned_activities")}
              />
            </div>

            <div className="form-group">
              <label htmlFor="budget_summary">Budget Summary</label>
              <textarea
                placeholder="Summarize how grant funds will be used."
                rows="4"
                {...fieldA11y("budget_summary")}
              />
            </div>

            <div className="form-group">
              <label htmlFor="evaluation_plan">Evaluation Plan</label>
              <textarea
                placeholder="How will you measure whether the project was successful?"
                rows="4"
                {...fieldA11y("evaluation_plan")}
              />
            </div>

            <div className="form-group">
              <label htmlFor="photo_filenames">Photo Filenames</label>
              <textarea
                placeholder={"front.jpg\nback.jpg"}
                rows="3"
                {...fieldA11y("photo_filenames")}
                aria-describedby="photo-hint"
              />
              <span id="photo-hint" className="field-hint">
                Optional. Enter one filename per line. Only the names are saved, not the image files.
              </span>
            </div>
          </>
        )}

        {step === 4 && (
          <dl className="review-grid">
            {reviewItems.map(([label, value]) => (
              <div className="review-item" key={label}>
                <dt>{label}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        )}
      </div>

      <Message type="error" id="grant-step-error">
        {error}
      </Message>
      <Message>{statusMessage}</Message>

      <div className="button-row">
        {step > 1 && (
          <button type="button" onClick={handleBack} className="secondary-btn">
            Back
          </button>
        )}

        {step < TOTAL_STEPS && (
          <button type="button" onClick={handleNext} className="primary-btn">
            Next
          </button>
        )}

        {step === TOTAL_STEPS && (
          <button type="button" onClick={handleSave} className="primary-btn" disabled={saving}>
            {saving ? "Saving..." : editingId ? "Update Grant Draft" : "Save Grant Draft"}
          </button>
        )}

        <button type="button" onClick={handleStartOver} className="secondary-btn">
          New Grant
        </button>
      </div>

      <div className="drafts-header">
        <h2>Saved Grant Drafts</h2>
        <div className="gold-line"></div>
        <button
          type="button"
          className="secondary-btn"
          onClick={handleExport}
          disabled={exporting || !clientId}
        >
          {exporting ? "Exporting..." : "Export JSON"}
        </button>
      </div>

      {draftsLoading ? (
        <p>Loading saved drafts...</p>
      ) : savedDrafts.length === 0 ? (
        <p>No saved drafts yet.</p>
      ) : (
        <ul className="draft-grid">
          {savedDrafts.map((draft) => (
            <li key={draft.id} className="draft-card">
              <div className="draft-card-top">
                <h3>{draft.grant_title}</h3>
                <StatusBadge status={draft.status} />
              </div>

              <p className="draft-id">Draft #{draft.id}</p>

              <p className={`draft-deadline ${urgencyClass(draft.days_until_deadline)}`}>
                {draft.deadline ? (
                  <>
                    <span>{formatDate(draft.deadline)}</span>
                    {!["awarded", "declined"].includes(draft.status) && (
                      <span> · {relativeDays(draft.days_until_deadline)}</span>
                    )}
                  </>
                ) : (
                  "No deadline set"
                )}
              </p>

              <div className="draft-photos">
                <strong>Photos</strong>
                {draft.photo_filenames?.length > 0 ? (
                  <ol>
                    {draft.photo_filenames.map((name, index) => (
                      <li key={`${index}-${name}`}>{name}</li>
                    ))}
                  </ol>
                ) : (
                  <span> None</span>
                )}
              </div>

              <div className="form-group compact">
                <label htmlFor={`status-${draft.id}`}>Status</label>
                <select
                  id={`status-${draft.id}`}
                  value={draft.status}
                  disabled={saving || LOCKED_STATUSES.includes(draft.status)}
                  onChange={(e) => handleStatusChange(draft, e.target.value)}
                >
                  {!GRANT_STATUSES.some((option) => option.value === draft.status) && (
                    <option value={draft.status}>{statusLabel(draft.status)}</option>
                  )}
                  {GRANT_STATUSES.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </div>

              {draft.open_reporting_count > 0 && (
                <p className="draft-reporting">
                  {draft.open_reporting_count} open reporting requirement
                  {draft.open_reporting_count === 1 ? "" : "s"}
                </p>
              )}

              {draft.status === "under_review" && (
                <button type="button" className="secondary-btn" disabled={saving}
                  onClick={() => handleEscalate(draft)}>
                  Escalate for Admin Review
                </button>
              )}
              <button
                type="button"
                onClick={() => handleUndoRedo(draft, "undo")}
                className="secondary-btn"
                disabled={saving || LOCKED_STATUSES.includes(draft.status)}
              >
                Undo
              </button>
              <button
                type="button"
                onClick={() => handleUndoRedo(draft, "redo")}
                className="secondary-btn"
                disabled={saving || LOCKED_STATUSES.includes(draft.status)}
              >
                Redo
              </button>
              <button
                type="button"
                onClick={() => handleEdit(draft)}
                className="secondary-btn"
                aria-label={`Edit draft ${draft.grant_title}`}
                disabled={LOCKED_STATUSES.includes(draft.status)}
              >
                Edit Draft
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default GrantTemplate;
