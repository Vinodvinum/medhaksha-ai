export function PlaceholderEditor() {
  return (
    <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-5">
      <p className="text-sm font-semibold text-slate-700">Monaco Editor placeholder</p>
      <p className="mt-2 text-sm leading-6 text-slate-500">
        This slot will host the browser-based coding editor for SQL, Python, and guided project tasks.
      </p>
    </div>
  );
}