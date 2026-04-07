'use client';

import { useState } from 'react';

import { LessonAssistant } from '@/components/assistant/LessonAssistant';
import { AuthGuard } from '@/components/auth/AuthGuard';
import { InteractiveCodeEditor } from '@/components/editor/InteractiveCodeEditor';
import { QuizCard } from '@/components/quiz/QuizCard';
import { useToast } from '@/hooks/useToast';
import { apiPost, submitQuizAnswer } from '@/lib/api';
import { PYTHON_EXERCISES, SQL_EXERCISES } from '@/lib/exerciseTemplates';
import type { Lesson, QuizQuestion } from '@/lib/types';
import type { LearningState } from '@/store/useLearningStore';
import { useLearningStore } from '@/store/useLearningStore';

export function LessonClient({ lesson, quizzes }: { lesson: Lesson; quizzes: QuizQuestion[] }) {
  const toast = useToast();
  const token = useLearningStore((state: LearningState) => state.token);
  const [saving, setSaving] = useState(false);
  const [status, setStatus] = useState('');

  const markComplete = async () => {
    setSaving(true);
    setStatus('');
    try {
      await apiPost(`/api/progress/lessons/${lesson.id}`, { completed: true, percentage: 100 }, token);
      setStatus('Progress saved. Great job!');
      toast.success('Progress saved. Great job!');
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Failed to save progress.';
      setStatus(message);
      toast.error(message);
    } finally {
      setSaving(false);
    }
  };

  const exercises = lesson.title.toLowerCase().includes('sql') ? SQL_EXERCISES : PYTHON_EXERCISES;

  return (
    <AuthGuard>
      <div className="grid gap-5">
      <article className="rounded-2xl border border-slate-200 bg-slate-50 p-5 dark:border-slate-800 dark:bg-slate-800/60">
        <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100">{lesson.title}</h2>
        <p className="mt-3 whitespace-pre-wrap text-sm leading-7 text-slate-700 dark:text-slate-300">{lesson.content_md}</p>
      </article>

      <InteractiveCodeEditor lessonId={lesson.id} exercises={exercises} />

      <LessonAssistant lessonTopic={lesson.title} lessonId={lesson.id} />

      {quizzes[0] ? (
        <QuizCard
          quiz={quizzes[0]}
          onSubmit={(answer) =>
            submitQuizAnswer(quizzes[0].id, answer, token).then((result) => {
              toast.info(result.feedback);
              return result.feedback;
            })
          }
        />
      ) : (
        <p className="rounded-xl border border-dashed border-slate-300 px-4 py-3 text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400">
          No quiz available for this lesson yet.
        </p>
      )}

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={markComplete}
          disabled={saving}
          className="rounded-xl bg-teal-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-teal-500 disabled:opacity-60"
        >
          {saving ? 'Saving...' : 'Mark lesson complete'}
        </button>
        {status ? (
          <span className="rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-600 dark:border-slate-700 dark:text-slate-300">
            {status}
          </span>
        ) : null}
      </div>
      </div>
    </AuthGuard>
  );
}
