'use client';

export default function LessonError({ reset }: { reset: () => void }) {
  return (
    <div className="rounded-2xl border border-rose-200 bg-rose-50 p-5 text-rose-800 dark:border-rose-800 dark:bg-rose-900/20 dark:text-rose-200">
      <p className="text-sm font-semibold">Could not load lesson workspace.</p>
      <button
        type="button"
        onClick={reset}
        className="mt-3 rounded-lg border border-rose-300 px-3 py-1 text-sm hover:bg-rose-100 dark:border-rose-700 dark:hover:bg-rose-900/30"
      >
        Retry
      </button>
    </div>
  );
}
