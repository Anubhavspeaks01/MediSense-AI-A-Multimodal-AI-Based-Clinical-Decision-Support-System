import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react';
import { extractApiErrorMessage } from '../services/api';
import { fetchSystemStatus } from '../services/systemService';
import type { SystemStatusResponse } from '../types/api';

interface SystemStatusContextValue {
  status: SystemStatusResponse | null;
  loading: boolean;
  error: string | null;
  refresh: () => Promise<void>;
}

const SystemStatusContext = createContext<SystemStatusContextValue | undefined>(undefined);

export function SystemStatusProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<SystemStatusResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await fetchSystemStatus();
      setStatus(data);
    } catch (err) {
      setError(extractApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return (
    <SystemStatusContext.Provider value={{ status, loading, error, refresh }}>
      {children}
    </SystemStatusContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useSystemStatus() {
  const ctx = useContext(SystemStatusContext);
  if (!ctx) {
    throw new Error('useSystemStatus must be used inside SystemStatusProvider');
  }
  return ctx;
}
