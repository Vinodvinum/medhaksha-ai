import { PageShell } from '@/components/layout/PageShell';
import { fetchLessonQuizzes, fetchLessons } from '@/lib/api';

import { LessonClient } from './LessonClient';

export default async function LessonPage({
  params,
}: {
  params: Promise<{ courseId: string; lessonId: string }>;
}) {
  const { courseId, lessonId } = await params;
  const lessonIdNum = Number(lessonId);

  // Backend currently exposes lessons by module; for MVP lesson page, we search across likely module ids.
  const candidateModuleIds = [1, 2, 3, 4, 5, 6];
  const allLessons = (
    await Promise.all(candidateModuleIds.map((id) => fetchLessons(id).catch(() => [])))
  ).flat();

  const lesson = allLessons.find((item) => item.id === lessonIdNum);
  const quizzes = await fetchLessonQuizzes(lessonIdNum).catch(() => []);

  if (!lesson) {
    return (
      <PageShell title="Lesson not found" subtitle="The lesson could not be loaded from the API.">
        <p className="text-sm text-slate-600 dark:text-slate-300">Course id: {courseId}, lesson id: {lessonId}</p>
      </PageShell>
    );
  }

  return (
    <PageShell
      title="Lesson Workspace"
      subtitle="Read the tutorial, write code in Monaco, complete quiz checks, and save progress to your dashboard."
    >
      <LessonClient lesson={lesson} quizzes={quizzes} />
    </PageShell>
  );
}
