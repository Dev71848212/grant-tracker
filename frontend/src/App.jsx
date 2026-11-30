import { useState } from "react";
import GrantTemplate from "./GrantTemplate";
import Message from "./components/Message";
import { api } from "./api";
import { useClients } from "./ClientContext";
import { ORGANIZATION_TYPES, organizationLabel } from "./constants";
import "./App.css";

const EMPTY_PROFILE = {
  organization_name: "",
  organization_type: "",
  mission: "",
  target_population: "",
  contact_name: "",
  contact_email: "",
};

function App() {
  const { clients, selectedClient, selectClient, addClient, loading, error: loadError } =
    useClients();

  const [formData, setFormData] = useState(EMPTY_PROFILE);
  const [showForm, setShowForm] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});
  const [saving, setSaving] = useState(false);

  // Show the form straight away when there are no profiles yet.
  const formVisible = showForm || (!loading && clients.length === 0);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
    setFieldErrors((current) => ({ ...current, [e.target.name]: undefined }));
    setMessage("");
    setError("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage("");
    setError("");

    try {
      const created = await api.createClient(formData);
      addClient(created);
      setFormData(EMPTY_PROFILE);
      setShowForm(false);
      setFieldErrors({});
      setMessage(`Client profile "${created.organization_name}" created successfully!`);
    } catch (err) {
      setFieldErrors(err.details || {});
      setError(err.message || "Something went wrong.");
    } finally {
      setSaving(false);
    }
  };

  const fieldProps = (name) => ({
    id: name,
    name,
    value: formData[name],
    onChange: handleChange,
    required: true,
    "aria-invalid": fieldErrors[name] ? "true" : undefined,
    "aria-describedby": fieldErrors[name] ? `${name}-error` : undefined,
  });

  const fieldError = (name) =>
    fieldErrors[name] ? (
      <span id={`${name}-error`} className="field-error">
        {[].concat(fieldErrors[name]).join(" ")}
      </span>
    ) : null;

  return (
    <>
      {/* =========================
          HERO
      ========================== */}
      <section className="hero">
        <span className="hero-label">Nonprofit Funding Platform</span>

        <h1>Turn ideas into funded projects.</h1>

        <p>
          Create organization profiles, prepare guided grant applications, save drafts, track
          deadlines, and manage reporting from one organized workspace.
        </p>
      </section>

      {/* =========================
          CLIENT PROFILE
      ========================== */}
      <section className="card" aria-labelledby="profile-heading">
        <div className="card-heading">
          <div>
            <h2 id="profile-heading">Client Profile</h2>
            <div className="gold-line"></div>

            <p>Choose a saved organization or add a new one before starting a grant application.</p>
          </div>
        </div>

        <Message type="error">{loadError}</Message>

        {clients.length > 0 && (
          <div className="profile-picker">
            <div className="form-group">
              <label htmlFor="client-select">Saved organizations</label>
              <select
                id="client-select"
                value={selectedClient?.id || ""}
                onChange={(e) => {
                  selectClient(e.target.value);
                  setMessage("");
                }}
              >
                <option value="">Select an organization</option>
                {clients.map((client) => (
                  <option key={client.id} value={client.id}>
                    {client.organization_name} ({organizationLabel(client.organization_type)})
                  </option>
                ))}
              </select>
            </div>

            <button
              type="button"
              className="secondary-btn"
              aria-expanded={formVisible}
              aria-controls="new-profile-form"
              onClick={() => setShowForm((value) => !value)}
            >
              {formVisible ? "Cancel new profile" : "+ New client profile"}
            </button>
          </div>
        )}

        {selectedClient && !formVisible && (
          <dl className="profile-summary">
            <div>
              <dt>Organization</dt>
              <dd>{selectedClient.organization_name}</dd>
            </div>
            <div>
              <dt>Type</dt>
              <dd>{organizationLabel(selectedClient.organization_type)}</dd>
            </div>
            <div>
              <dt>Contact</dt>
              <dd>
                {selectedClient.contact_name} · {selectedClient.contact_email}
              </dd>
            </div>
            <div className="full-width">
              <dt>Mission</dt>
              <dd>{selectedClient.mission}</dd>
            </div>
          </dl>
        )}

        {formVisible && (
          <form id="new-profile-form" onSubmit={handleSubmit}>
            <div className="form-grid">
              <div className="form-group">
                <label htmlFor="organization_name">Organization Name</label>
                <input
                  type="text"
                  placeholder="Example: Detroit Youth Foundation"
                  maxLength={200}
                  {...fieldProps("organization_name")}
                />
                {fieldError("organization_name")}
              </div>

              <div className="form-group">
                <label htmlFor="organization_type">Organization Type</label>
                <select {...fieldProps("organization_type")}>
                  <option value="">Select organization type</option>
                  {ORGANIZATION_TYPES.map((type) => (
                    <option key={type.value} value={type.value}>
                      {type.label}
                    </option>
                  ))}
                </select>
                {fieldError("organization_type")}
              </div>

              <div className="form-group full-width">
                <label htmlFor="mission">Organization Mission</label>
                <textarea
                  placeholder="Describe the organization's mission..."
                  rows="4"
                  {...fieldProps("mission")}
                />
                {fieldError("mission")}
              </div>

              <div className="form-group full-width">
                <label htmlFor="target_population">Target Population</label>
                <textarea
                  placeholder="Who does your organization serve?"
                  rows="3"
                  {...fieldProps("target_population")}
                />
                {fieldError("target_population")}
              </div>

              <div className="form-group">
                <label htmlFor="contact_name">Contact Name</label>
                <input type="text" placeholder="Full name" maxLength={100} {...fieldProps("contact_name")} />
                {fieldError("contact_name")}
              </div>

              <div className="form-group">
                <label htmlFor="contact_email">Contact Email</label>
                <input
                  type="email"
                  placeholder="name@example.com"
                  autoComplete="email"
                  {...fieldProps("contact_email")}
                />
                {fieldError("contact_email")}
              </div>
            </div>

            <div className="button-row">
              <button type="submit" className="primary-btn" disabled={saving}>
                {saving ? "Saving..." : "Create Client Profile"}
              </button>
            </div>
          </form>
        )}

        <Message type="error">{error}</Message>
        <Message>{message}</Message>
      </section>

      {/* =========================
          GRANT APPLICATION
      ========================== */}
      {selectedClient ? (
        <GrantTemplate
          key={selectedClient.id}
          organizationType={selectedClient.organization_type}
          clientId={selectedClient.id}
        />
      ) : (
        <section className="card" aria-labelledby="grant-placeholder-heading">
          <div className="card-heading">
            <div>
              <h2 id="grant-placeholder-heading">Guided Grant Application</h2>
              <div className="gold-line"></div>
              <p>
                {loading
                  ? "Loading saved organizations..."
                  : "Select or create a client profile to begin a guided grant application."}
              </p>
            </div>
          </div>
        </section>
      )}
    </>
  );
}

export default App;
