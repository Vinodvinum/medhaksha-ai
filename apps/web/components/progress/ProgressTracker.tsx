type ProgressItem = {
  label: string;
  value: number;
};

export function ProgressTracker({ items }: { items: ProgressItem[] }) {
  return (
    <div className="grid gap-4">
      {items.map((item) => (
        <article key={item.label} className="rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
          <div className="mb-2 flex items-center justify-between text-sm">
            <span className="font-medium text-slate-700 dark:text-slate-200">{item.label}</span>
            <span className="text-slate-500 dark:text-slate-400">{item.value}%</span>
          </div>
          <div className="h-2 rounded-full bg-slate-100 dark:bg-slate-800">
            <div className="h-2 rounded-full bg-teal-600" style={{ width: `${Math.min(100, Math.max(0, item.value))}%` }} />
          </div>
        </article>
      ))}
    </div>
  );
}
