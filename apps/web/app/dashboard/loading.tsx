export default function DashboardLoading() {
  return (
    <div className="grid gap-4">
      <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <div className="h-6 w-48 animate-pulse rounded bg-slate-200 dark:bg-slate-700" />
        <div className="mt-3 h-4 w-72 animate-pulse rounded bg-slate-100 dark:bg-slate-800" />
        <div className="mt-5 grid gap-3 sm:grid-cols-2">
          <div className="h-24 animate-pulse rounded-xl bg-slate-100 dark:bg-slate-800" />
          <div className="h-24 animate-pulse rounded-xl bg-slate-100 dark:bg-slate-800" />
        </div>
      </div>
    </div>
  );
}
