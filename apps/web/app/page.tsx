import Link from 'next/link';

import { ThemeToggle } from '@/components/layout/ThemeToggle';
import { fetchCourses } from '@/lib/api';

export default async function HomePage() {
  const courses = await fetchCourses().catch(() => []);

  return (
    <main className="min-h-screen px-4 py-6 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <div className="mb-4 flex justify-end">
          <ThemeToggle />
        </div>

        <section className="rounded-3xl border border-slate-200 bg-white/95 p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900/90 sm:p-8">
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-teal-600 dark:text-teal-400">AI Learning Platform</p>
          <h1 className="mt-3 max-w-3xl text-3xl font-black leading-tight text-slate-950 dark:text-slate-100 sm:text-5xl">
            Learn job-ready AI and data skills with interactive lessons, coding, and real projects.
          </h1>
          <p className="mt-5 max-w-2xl text-sm leading-7 text-slate-600 dark:text-slate-300 sm:text-base">
            Structured modules, Monaco-powered coding practice, quizzes, and progress tracking built for modern career paths.
          </p>

          <div className="mt-6 flex flex-wrap gap-3">
            <Link href="/dashboard" className="rounded-xl bg-teal-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-teal-500">
              Open dashboard
            </Link>
            <Link href="/auth/signup" className="rounded-xl border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800">
              Create account
            </Link>
          </div>
        </section>

        <section className="mt-6 rounded-3xl border border-slate-200 bg-white/95 p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900/90 sm:p-8">
          <header className="mb-5 flex items-center justify-between">
            <h2 className="text-2xl font-bold text-slate-950 dark:text-slate-100">Courses</h2>
            <span className="text-sm text-slate-500 dark:text-slate-400">{courses.length} available</span>
          </header>

          <div className="grid gap-4 md:grid-cols-2">
            {courses.map((course) => (
              <article key={course.id} className="rounded-2xl border border-slate-200 bg-slate-50 p-5 dark:border-slate-800 dark:bg-slate-800/60">
                <p className="text-xs uppercase tracking-[0.18em] text-teal-600 dark:text-teal-400">{course.slug}</p>
                <h3 className="mt-2 text-xl font-semibold text-slate-900 dark:text-slate-100">{course.title}</h3>
                <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-300">{course.description}</p>
                <Link href={`/courses/${course.id}`} className="mt-4 inline-flex rounded-xl bg-slate-900 px-4 py-2 text-sm font-semibold text-white transition hover:bg-slate-700 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-slate-200">
                  View modules
                </Link>
              </article>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}