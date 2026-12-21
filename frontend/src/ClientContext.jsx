import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api } from "./api";

const STORAGE_KEY = "clientId";
const ClientContext = createContext(null);

function readStoredId() {
  try {
    return Number(localStorage.getItem(STORAGE_KEY)) || null;
  } catch {
    return null;
  }
}

function storeId(id) {
  try {
    if (id) localStorage.setItem(STORAGE_KEY, String(id));
    else localStorage.removeItem(STORAGE_KEY);
  } catch {
    // Storage can be unavailable (private mode); selection then lasts for the session only.
  }
}

// Loads saved client profiles from the backend and remembers which one is
// selected, so the selection and its organization type survive a refresh.
export function ClientProvider({ children }) {
  const [clients, setClients] = useState([]);
  const [selectedId, setSelectedId] = useState(readStoredId);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const refreshClients = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.listClients();
      setClients(data);
      setError("");
      // Drop a stored id that no longer exists in the database.
      setSelectedId((current) => {
        const valid = data.some((client) => client.id === current) ? current : null;
        storeId(valid);
        return valid;
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshClients();
  }, [refreshClients]);

  const selectClient = useCallback((id) => {
    const value = id ? Number(id) : null;
    storeId(value);
    setSelectedId(value);
  }, []);

  const addClient = useCallback((client) => {
    setClients((current) =>
      [...current.filter((c) => c.id !== client.id), client].sort((a, b) =>
        a.organization_name.localeCompare(b.organization_name),
      ),
    );
    storeId(client.id);
    setSelectedId(client.id);
  }, []);

  const value = useMemo(
    () => ({
      clients,
      selectedClient: clients.find((client) => client.id === selectedId) || null,
      selectedId,
      selectClient,
      addClient,
      refreshClients,
      loading,
      error,
    }),
    [clients, selectedId, selectClient, addClient, refreshClients, loading, error],
  );

  return <ClientContext.Provider value={value}>{children}</ClientContext.Provider>;
}

export function useClients() {
  const context = useContext(ClientContext);
  if (!context) throw new Error("useClients must be used inside <ClientProvider>");
  return context;
}
