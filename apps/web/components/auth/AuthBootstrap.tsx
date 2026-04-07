'use client';

import { useEffect } from 'react';

import { fetchAuthSession } from '@/lib/api';
import type { LearningState } from '@/store/useLearningStore';
import { useLearningStore } from '@/store/useLearningStore';

export function AuthBootstrap() {
  const setAuthSession = useLearningStore((state: LearningState) => state.setAuthSession);
  const clearAuthSession = useLearningStore((state: LearningState) => state.clearAuthSession);
  const setAuthLoading = useLearningStore((state: LearningState) => state.setAuthLoading);

  useEffect(() => {
    let mounted = true;
    setAuthLoading(true);

    fetchAuthSession()
      .then((user) => {
        if (!mounted) {
          return;
        }
        setAuthSession(user);
      })
      .catch(() => {
        if (!mounted) {
          return;
        }
        clearAuthSession();
      })
      .finally(() => {
        if (!mounted) {
          return;
        }
        setAuthLoading(false);
      });

    return () => {
      mounted = false;
    };
  }, [setAuthSession, clearAuthSession, setAuthLoading]);

  return null;
}
