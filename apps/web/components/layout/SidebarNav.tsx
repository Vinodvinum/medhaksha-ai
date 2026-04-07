'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

const navItems = [
  { href: '/', label: 'Home' },
  { href: '/dashboard', label: 'Dashboard' },
  { href: '/courses/1', label: 'Course' },
  { href: '/auth/login', label: 'Login' },
];

export function SidebarNav() {
  const pathname = usePathname();

  return (
    <aside className="w-full rounded-2xl border border-slate-200 bg-white/90 p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900/80 lg:sticky lg:top-5 lg:h-fit">
      <div className="mb-5">
        <p className="text-xs uppercase tracking-[0.22em] text-teal-600 dark:text-teal-400">AI Learning</p>
        <h2 className="mt-2 text-lg font-bold text-slate-900 dark:text-slate-100">Career Platform</h2>
      </div>

      <nav className="grid gap-2">
        {navItems.map((item) => {
          const active = item.href === '/'
            ? pathname === '/'
            : pathname === item.href || pathname.startsWith(`${item.href}/`);
          return (
            <Link
              key={item.href}
              href={item.href}
              className={active
                ? 'rounded-xl bg-teal-600 px-3 py-2 text-sm font-semibold text-white'
                : 'rounded-xl px-3 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'}
            >
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="mt-6 rounded-xl border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-800/60">
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-500 dark:text-slate-400">Tip</p>
        <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-300">
          Move course-by-course, complete quizzes, and submit projects to keep your dashboard progress accurate.
        </p>
      </div>
    </aside>
  );
}
