// Central place for every call to the Django API.
// Set VITE_API_URL in frontend/.env to point at a different backend.
const API_BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(message, status, details) {
    super(message);
    this.status = status;
    this.details = details;
  }
}

// Turns a DRF error body ({"field": ["msg"]}) into one readable sentence.
function describeErrors(details) {
  if (!details || typeof details !== "object") return "";
  return Object.entries(details)
    .map(([field, messages]) => {
      const text = Array.isArray(messages) ? messages.join(" ") : String(messages);
      return field === "detail" || field === "non_field_errors" ? text : `${field.replaceAll("_", " ")}: ${text}`;
    })
    .join(" ");
}

async function request(path, { method = "GET", body, params } = {}) {
  const url = new URL(`${API_BASE}${path}`);
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") url.searchParams.set(key, value);
  });

  let response;
  try {
    response = await fetch(url, {
      method,
      headers: body === undefined ? {} : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError("Could not connect to the backend. Is the Django server running?", 0);
  }

  if (response.status === 204) return null;

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = describeErrors(data);
    throw new ApiError(detail || `Request failed (${response.status}).`, response.status, data);
  }
  return data;
}

export const api = {
  listClients: () => request("/clients/"),
  getClient: (id) => request(`/clients/${id}/`),
  createClient: (data) => request("/clients/", { method: "POST", body: data }),
  updateClient: (id, data) => request(`/clients/${id}/`, { method: "PATCH", body: data }),

  listGrants: (params) => request("/grants/", { params }),
  exportGrants: (clientId) => request("/grants/export/", { params: { client: clientId } }),
  escalateGrant: (id, reason = "") => request(`/grants/${id}/escalate/`, {
    method: "POST", body: { reason },
  }),
  undoGrant: (id) => request(`/grants/${id}/undo/`, { method: "POST" }),
  redoGrant: (id) => request(`/grants/${id}/redo/`, { method: "POST" }),
  createGrant: (data) => request("/grants/", { method: "POST", body: data }),
  replaceGrant: (id, data) => request(`/grants/${id}/`, { method: "PUT", body: data }),
  updateGrant: (id, data) => request(`/grants/${id}/`, { method: "PATCH", body: data }),
  upcomingDeadlines: (params) => request("/grants/upcoming/", { params }),
  reminders: (params) => request("/reminders/", { params }),

  listRequirements: (params) => request("/reporting/", { params }),
  createRequirement: (data) => request("/reporting/", { method: "POST", body: data }),
  updateRequirement: (id, data) => request(`/reporting/${id}/`, { method: "PATCH", body: data }),
  setRequirementComplete: (id, isComplete = true) =>
    request(`/reporting/${id}/complete/`, { method: "POST", body: { is_complete: isComplete } }),
  deleteRequirement: (id) => request(`/reporting/${id}/`, { method: "DELETE" }),
};

// Lets the reminder banner refresh as soon as a grant's deadline or status changes.
export const GRANTS_CHANGED_EVENT = "grants-changed";
export function notifyGrantsChanged() {
  window.dispatchEvent(new Event(GRANTS_CHANGED_EVENT));
}
