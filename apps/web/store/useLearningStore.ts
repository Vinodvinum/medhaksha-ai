'use client';

import { create } from 'zustand';
import { createJSONStorage, persist } from 'zustand/middleware';

type AuthUser = {
  id: number;
  email: string;
  full_name: string;
  role: string;
};

type LearningState = {
  token: string | null;
  authUser: AuthUser | null;
  authChecked: boolean;
  authLoading: boolean;
  setToken: (token: string | null) => void;
  setAuthSession: (user: AuthUser | null) => void;
  setAuthLoading: (loading: boolean) => void;
  setAuthChecked: (checked: boolean) => void;
  clearAuthSession: () => void;
  selectedCourseId: number | null;
  setSelectedCourseId: (courseId: number | null) => void;
};

export type { LearningState };

export const useLearningStore = create<LearningState>()(
  persist(
    (set) => ({
      token: null,
      authUser: null,
      authChecked: false,
      authLoading: false,
      setToken: (token) => set({ token }),
      setAuthSession: (authUser) => set({ authUser, authChecked: true }),
      setAuthLoading: (authLoading) => set({ authLoading }),
      setAuthChecked: (authChecked) => set({ authChecked }),
      clearAuthSession: () => set({ token: null, authUser: null, authChecked: true, authLoading: false }),
      selectedCourseId: null,
      setSelectedCourseId: (selectedCourseId) => set({ selectedCourseId }),
    }),
    {
      name: 'learning-state',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        selectedCourseId: state.selectedCourseId,
      }),
    },
  ),
);
