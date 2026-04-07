'use client';

import { usePathname, useRouter } from 'next/navigation';
import type { ReactNode } from 'react';
import { useEffect } from 'react';

import type { LearningState } from '@/store/useLearningStore';
import { useLearningStore } from '@/store/useLearningStore';

export function AuthGuard({ children }: { children: ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const authUser = useLearningStore((state: LearningState) => state.authUser);
  const authChecked = useLearningStore((state: LearningState) => state.authChecked);
  const authLoading = useLearningStore((state: LearningState) => state.authLoading);

  useEffect(() => {
    if (!authLoading && authChecked && !authUser) {
      router.replace(`/auth/login?next=${encodeURIComponent(pathname || '/dashboard')}`);
    }
  }, [authLoading, authChecked, authUser, pathname, router]);

  if (authLoading || !authChecked) {
    return (
      <div className="rounded-2xl border border-slate-200 bg-white p-5 text-sm text-slate-600 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-300">
        Validating your session...
      </div>
    );
  }

  if (!authUser) {
    return (
      <div className="rounded-2xl border border-amber-200 bg-amber-50 p-5 text-sm text-amber-800 dark:border-amber-800 dark:bg-amber-900/20 dark:text-amber-200">
        Redirecting to login...
      </div>
    );
  }

  return <>{children}</>;
}
