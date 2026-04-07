import Link from 'next/link';

import { PageShell } from '@/components/layout/PageShell';
import { fetchLessons, fetchModules } from '@/lib/api';

export default async function CoursePage({ params }: { params: Promise<{ courseId: string }> }) {
  const { courseId } = await params;
  const numericCourseId = Number(courseId);

  const modules = await fetchModules(numericCourseId).catch(() => []);
  const lessonsByModule = await Promise.all(
    modules.map(async (module) => ({
      module,
      lessons: await fetchLessons(module.id).catch(() => []),
    })),
  );

  return (
    <PageShell
      title="Course Modules"
      subtitle="Explore module-by-module learning paths and move directly into lessons with coding and quizzes."
    >
      <div className="grid gap-5">
        {lessonsByModule.map(({ module, lessons }) => (
          <article key={module.id} className="rounded-2xl border border-slate-200 bg-slate-50 p-5 dark:border-slate-800 dark:bg-slate-800/60">
            <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100">{module.title}</h2>
            <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-300">{module.description}</p>

            <div className="mt-4 grid gap-3">
              {lessons.map((lesson) => (
                <Link
                  key={lesson.id}
                  href={`/courses/${courseId}/lessons/${lesson.id}`}
                  className="rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm font-medium text-slate-700 transition hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
                >
                  {lesson.title}
                </Link>
              ))}
              {lessons.length === 0 ? (
                <p className="rounded-xl border border-dashed border-slate-300 px-4 py-3 text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400">
                  No lessons found for this module yet.
                </p>
              ) : null}
            </div>
          </article>
        ))}

        {modules.length === 0 ? (
          <p className="rounded-xl border border-dashed border-slate-300 px-4 py-4 text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400">
            No modules found for this course. Make sure backend seed data exists.
          </p>
        ) : null}
      </div>
    </PageShell>
  );
}
