import { createContext, useCallback, useContext, useState, type ReactNode } from 'react';

export interface ActivityEntry {
  id: string;
  module: 'xray' | 'laboratory' | 'chatbot';
  action: string;
  outcome: string;
  timestamp: string;
}

interface SessionActivityContextValue {
  activities: ActivityEntry[];
  recordActivity: (entry: Omit<ActivityEntry, 'id' | 'timestamp'>) => void;
  clearActivities: () => void;
}

const SessionActivityContext = createContext<SessionActivityContextValue | undefined>(undefined);

export function SessionActivityProvider({ children }: { children: ReactNode }) {
  const [activities, setActivities] = useState<ActivityEntry[]>([]);

  const recordActivity = useCallback((entry: Omit<ActivityEntry, 'id' | 'timestamp'>) => {
    const newEntry: ActivityEntry = {
      ...entry,
      id: `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };
    setActivities((prev) => [newEntry, ...prev].slice(0, 12));
  }, []);

  const clearActivities = useCallback(() => {
    setActivities([]);
  }, []);

  return (
    <SessionActivityContext.Provider value={{ activities, recordActivity, clearActivities }}>
      {children}
    </SessionActivityContext.Provider>
  );
}

// eslint-disable-next-line react-refresh/only-export-components
export function useSessionActivity() {
  const ctx = useContext(SessionActivityContext);
  if (!ctx) {
    throw new Error('useSessionActivity must be used inside SessionActivityProvider');
  }
  return ctx;
}
