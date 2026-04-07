import type { ReactNode } from 'react';

import { SidebarNav } from '@/components/layout/SidebarNav';
import { ThemeToggle } from '@/components/layout/ThemeToggle';

export function PageShell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <main className="min-h-screen px-4 py-5 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <div className="mb-4 flex items-center justify-end">
          <ThemeToggle />
        </div>
        <div className="grid gap-4 lg:grid-cols-[280px_1fr]">
          <SidebarNav />

          <section className="rounded-3xl border border-slate-200 bg-white/95 p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900/85 sm:p-6">
            <header className="mb-6">
              <h1 className="text-2xl font-black text-slate-900 dark:text-slate-100 sm:text-3xl">{title}</h1>
              <p className="mt-2 max-w-3xl text-sm leading-7 text-slate-600 dark:text-slate-300">{subtitle}</p>
            </header>
            {children}
          </section>
        </div>
      </div>
    </main>
  );
}
