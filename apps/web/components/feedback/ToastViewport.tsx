'use client';

import { useToastStore } from '@/store/useToastStore';

function toastClass(type: 'success' | 'error' | 'info'): string {
  if (type === 'success') {
    return 'border-emerald-200 bg-emerald-50 text-emerald-900 dark:border-emerald-800 dark:bg-emerald-900/30 dark:text-emerald-100';
  }
  if (type === 'error') {
    return 'border-rose-200 bg-rose-50 text-rose-900 dark:border-rose-800 dark:bg-rose-900/30 dark:text-rose-100';
  }
  return 'border-sky-200 bg-sky-50 text-sky-900 dark:border-sky-800 dark:bg-sky-900/30 dark:text-sky-100';
}

export function ToastViewport() {
  const toasts = useToastStore((state) => state.toasts);
  const removeToast = useToastStore((state) => state.removeToast);

  return (
    <div className="pointer-events-none fixed right-4 top-4 z-[100] flex w-[min(92vw,420px)] flex-col gap-2">
      {toasts.map((toast) => (
        <div
          key={toast.id}
          className={`pointer-events-auto rounded-xl border px-3 py-2 text-sm shadow-sm backdrop-blur ${toastClass(toast.type)}`}
        >
          <div className="flex items-start justify-between gap-3">
            <p className="leading-6">{toast.message}</p>
            <button
              type="button"
              onClick={() => removeToast(toast.id)}
              className="rounded-md px-1 text-xs opacity-70 transition hover:opacity-100"
              aria-label="Dismiss"
            >
              x
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
