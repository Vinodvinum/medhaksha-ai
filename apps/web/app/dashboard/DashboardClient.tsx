'use client';

import { useEffect, useState } from 'react';

import { AuthGuard } from '@/components/auth/AuthGuard';
import { ProgressTracker } from '@/components/progress/ProgressTracker';
import { useToast } from '@/hooks/useToast';
import { fetchProgress } from '@/lib/api';
import type { LearningState } from '@/store/useLearningStore';
import { useLearningStore } from '@/store/useLearningStore';

export function DashboardClient() {
  const toast = useToast();
  const token = useLearningStore((state: LearningState) => state.token);
  const [summary, setSummary] = useState<{ completed_lessons: number; average_completion_percentage: number } | null>(
    null,
  );
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>('');

  const loadProgress = () => {
    setLoading(true);
    fetchProgress(token)
      .then((data) => {
        setSummary(data);
        setError('');
      })
      .catch((err) => {
        const message = err instanceof Error ? err.message : 'Unable to load progress';
        setError(message);
        toast.error(message);
      })
      .finally(() => {
        setLoading(false);
      });
  };

  useEffect(() => {
    loadProgress();
  }, [token]);

  const trackerData = [
    { label: 'Lesson completion', value: summary?.average_completion_percentage ?? 0 },
    { label: 'Quiz readiness', value: Math.min(100, (summary?.completed_lessons ?? 0) * 12) },
    { label: 'Project momentum', value: Math.min(100, (summary?.completed_lessons ?? 0) * 8) },
  ];

  return (
    <AuthGuard>
      <div className="grid gap-5">
      <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5 dark:border-slate-800 dark:bg-slate-800/60">
        <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">Your Progress Snapshot</h2>
        <p className="mt-2 text-sm leading-7 text-slate-600 dark:text-slate-300">
          Track completion status across lessons, quizzes, and projects in one place.
        </p>
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <div className="rounded-xl bg-white p-4 dark:bg-slate-900">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-500 dark:text-slate-400">Completed lessons</p>
            <p className="mt-2 text-2xl font-black text-slate-900 dark:text-slate-100">{loading ? '...' : (summary?.completed_lessons ?? 0)}</p>
          </div>
          <div className="rounded-xl bg-white p-4 dark:bg-slate-900">
            <p className="text-xs uppercase tracking-[0.2em] text-slate-500 dark:text-slate-400">Avg completion</p>
            <p className="mt-2 text-2xl font-black text-slate-900 dark:text-slate-100">
              {loading ? '...' : `${summary?.average_completion_percentage ?? 0}%`}
            </p>
          </div>
        </div>
        {error ? (
          <div className="mt-3 flex items-center gap-3">
            <p className="text-sm text-rose-600 dark:text-rose-400">{error}</p>
            <button
              type="button"
              onClick={loadProgress}
              className="rounded-lg border border-slate-300 px-2 py-1 text-xs text-slate-700 dark:border-slate-700 dark:text-slate-200"
            >
              Retry
            </button>
          </div>
        ) : null}
      </div>

      <ProgressTracker items={trackerData} />
      </div>
    </AuthGuard>
  );
}
