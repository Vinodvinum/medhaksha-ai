'use client';

import { useState } from 'react';

type QuizData = {
  id: number;
  question_text: string;
  options: string[];
  explanation: string;
};

export function QuizCard({ quiz, onSubmit }: { quiz: QuizData; onSubmit: (answer: string) => Promise<string> }) {
  const [selected, setSelected] = useState<string>('');
  const [feedback, setFeedback] = useState<string>('');
  const [loading, setLoading] = useState(false);

  const submit = async () => {
    if (!selected) {
      setFeedback('Please choose an option first.');
      return;
    }

    setLoading(true);
    try {
      const result = await onSubmit(selected);
      setFeedback(result);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">Quick Quiz</h3>
      <p className="mt-2 text-sm leading-7 text-slate-600 dark:text-slate-300">{quiz.question_text}</p>

      <div className="mt-4 grid gap-2">
        {quiz.options.map((option) => (
          <button
            key={option}
            type="button"
            onClick={() => setSelected(option)}
            className={selected === option
              ? 'rounded-xl border border-teal-500 bg-teal-50 px-3 py-2 text-left text-sm font-medium text-teal-700 dark:bg-teal-900/30 dark:text-teal-300'
              : 'rounded-xl border border-slate-200 px-3 py-2 text-left text-sm text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800'}
          >
            {option}
          </button>
        ))}
      </div>

      <div className="mt-4 flex flex-wrap gap-3">
        <button
          type="button"
          onClick={submit}
          disabled={loading}
          className="rounded-xl bg-teal-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-teal-500 disabled:opacity-60"
        >
          {loading ? 'Checking...' : 'Submit'}
        </button>
        <span className="rounded-xl border border-slate-200 px-3 py-2 text-xs text-slate-500 dark:border-slate-700 dark:text-slate-400">
          {quiz.explanation}
        </span>
      </div>

      {feedback ? (
        <p className="mt-3 rounded-xl bg-slate-50 px-3 py-2 text-sm text-slate-700 dark:bg-slate-800 dark:text-slate-300">
          {feedback}
        </p>
      ) : null}
    </div>
  );
}
