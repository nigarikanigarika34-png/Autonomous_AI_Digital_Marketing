import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api } from "../services/api";
import type { Business, MarketingStrategy } from "../types";
import { useAuth } from "./AuthContext";

interface WorkspaceContextValue {
  businesses: Business[];
  selectedBusinessId: number | null;
  setSelectedBusinessId: (id: number | null) => void;
  strategies: MarketingStrategy[];
  selectedStrategyId: number | null;
  setSelectedStrategyId: (id: number | null) => void;
  refreshBusinesses: (selectId?: number) => Promise<void>;
  refreshStrategies: (businessId: number, selectId?: number) => Promise<void>;
}

const WorkspaceContext = createContext<WorkspaceContextValue | undefined>(undefined);

export function WorkspaceProvider({ children }: { children: React.ReactNode }) {
  const { user } = useAuth();
  const [businesses, setBusinesses] = useState<Business[]>([]);
  const [selectedBusinessId, setSelectedBusinessId] = useState<number | null>(null);
  const [strategies, setStrategies] = useState<MarketingStrategy[]>([]);
  const [selectedStrategyId, setSelectedStrategyId] = useState<number | null>(null);

  const refreshStrategies = useCallback(async (businessId: number, selectId?: number) => {
    try {
      const list = await api.listBusinessStrategies(businessId);
      setStrategies(list);
      if (selectId) {
        setSelectedStrategyId(selectId);
      } else if (list.length > 0) {
        setSelectedStrategyId((prev) =>
          prev && list.some((s) => s.id === prev) ? prev : list[0].id
        );
      } else {
        setSelectedStrategyId(null);
      }
    } catch {
      setStrategies([]);
      setSelectedStrategyId(null);
    }
  }, []);

  const refreshBusinesses = useCallback(
    async (selectId?: number) => {
      if (!user) {
        setBusinesses([]);
        setSelectedBusinessId(null);
        return;
      }
      try {
        const list = await api.listBusinesses();
        setBusinesses(list);
        const nextId =
          selectId ??
          (selectedBusinessId && list.some((b) => b.id === selectedBusinessId)
            ? selectedBusinessId
            : list[0]?.id ?? null);
        setSelectedBusinessId(nextId);
        if (nextId) {
          await refreshStrategies(nextId);
        } else {
          setStrategies([]);
          setSelectedStrategyId(null);
        }
      } catch {
        setBusinesses([]);
      }
    },
    [user, selectedBusinessId, refreshStrategies]
  );

  useEffect(() => {
    if (user) {
      void refreshBusinesses();
    } else {
      setBusinesses([]);
      setSelectedBusinessId(null);
      setStrategies([]);
      setSelectedStrategyId(null);
    }
  }, [user]);

  useEffect(() => {
    if (user && selectedBusinessId) {
      void refreshStrategies(selectedBusinessId);
    }
  }, [user, selectedBusinessId, refreshStrategies]);

  return (
    <WorkspaceContext.Provider
      value={{
        businesses,
        selectedBusinessId,
        setSelectedBusinessId,
        strategies,
        selectedStrategyId,
        setSelectedStrategyId,
        refreshBusinesses,
        refreshStrategies,
      }}
    >
      {children}
    </WorkspaceContext.Provider>
  );
}

export function useWorkspace() {
  const ctx = useContext(WorkspaceContext);
  if (!ctx) throw new Error("useWorkspace must be used inside WorkspaceProvider");
  return ctx;
}
