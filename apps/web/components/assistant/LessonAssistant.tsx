'use client';

import { useMemo, useState } from 'react';

import { askAssistantStream } from '@/lib/api';
import type { AssistantMode } from '@/lib/types';

type AssistantMessage = {
  role: 'user' | 'assistant';
  text: string;
  source?: string;
};

const MODE_LABELS: Record<AssistantMode, string> = {
  doubt: 'Clear my doubt',
  explain: 'Explain simply',
  code: 'Generate code',
  debug: 'Debug code',
};

export function LessonAssistant({ lessonTopic, lessonId }: { lessonTopic: string; lessonId: number }) {
  const [mode, setMode] = useState<AssistantMode>('explain');
  const [question, setQuestion] = useState('');
  const [code, setCode] = useState('');
  const [messages, setMessages] = useState<AssistantMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [sessionId, setSessionId] = useState<number | null>(null);

  const needsCodeInput = useMemo(() => mode === 'code' || mode === 'debug', [mode]);

  const sendQuestion = async () => {
    if (!question.trim()) {
      setError('Please enter your question first.');
      return;
    }

    setError('');
    setLoading(true);

    const userMessage: AssistantMessage = {
      role: 'user',
      text: question.trim(),
    };

    setMessages((prev) => [...prev, userMessage]);

    try {
      setMessages((prev) => [...prev, { role: 'assistant', text: '', source: 'streaming' }]);

      const payload = {
        session_id: sessionId ?? undefined,
        lesson_id: lessonId,
        lesson_topic: lessonTopic,
        question: question.trim(),
        mode,
        code: needsCodeInput && code.trim() ? code.trim() : undefined,
      };

      await askAssistantStream(payload, {
        onToken: (delta) => {
          setMessages((prev) => {
            if (prev.length === 0) {
              return prev;
            }
            const copy = [...prev];
            const last = copy[copy.length - 1];
            copy[copy.length - 1] = {
              ...last,
              text: `${last.text}${delta}`,
            };
            return copy;
          });
        },
        onDone: (response) => {
          setSessionId(response.session_id);
          setMessages((prev) => {
            if (prev.length === 0) {
              return prev;
            }
            const copy = [...prev];
            const last = copy[copy.length - 1];
            copy[copy.length - 1] = {
              ...last,
              text: response.answer,
              source: response.source,
            };
            return copy;
          });
        },
        onError: (streamError) => {
          setError(streamError);
        },
      });

      setQuestion('');
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : 'Assistant request failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">AI Lesson Assistant</h3>
        <span className="rounded-lg bg-slate-100 px-2 py-1 text-xs text-slate-600 dark:bg-slate-800 dark:text-slate-300">
          Topic: {lessonTopic}
        </span>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {(Object.keys(MODE_LABELS) as AssistantMode[]).map((value) => (
          <button
            key={value}
            type="button"
            onClick={() => setMode(value)}
            className={mode === value
              ? 'rounded-xl border border-teal-500 bg-teal-50 px-3 py-2 text-sm font-medium text-teal-700 dark:bg-teal-900/30 dark:text-teal-300'
              : 'rounded-xl border border-slate-200 px-3 py-2 text-sm text-slate-700 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300 dark:hover:bg-slate-800'}
          >
            {MODE_LABELS[value]}
          </button>
        ))}
      </div>

      <div className="mt-4 grid gap-3">
        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask a question about this lesson..."
          rows={3}
          className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none transition focus:border-teal-500 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100"
        />

        {needsCodeInput ? (
          <textarea
            value={code}
            onChange={(event) => setCode(event.target.value)}
            placeholder={mode === 'debug' ? 'Paste code you want to debug...' : 'Optional: add code context...'}
            rows={6}
            className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2 font-mono text-xs text-slate-900 outline-none transition focus:border-teal-500 dark:border-slate-700 dark:bg-slate-950 dark:text-slate-100"
          />
        ) : null}

        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={sendQuestion}
            disabled={loading}
            className="rounded-xl bg-teal-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-teal-500 disabled:opacity-60"
          >
            {loading ? 'Thinking...' : 'Ask Assistant'}
          </button>
          {error ? <p className="text-sm text-rose-600 dark:text-rose-400">{error}</p> : null}
        </div>
      </div>

      <div className="mt-5 grid gap-3">
        {messages.length === 0 ? (
          <p className="rounded-xl border border-dashed border-slate-300 px-3 py-2 text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400">
            Ask for explanations, implementation examples, or debugging help tied to this lesson.
          </p>
        ) : null}

        {messages.map((message, index) => (
          <article
            key={`${message.role}-${index}`}
            className={message.role === 'assistant'
              ? 'rounded-xl border border-teal-200 bg-teal-50 px-3 py-3 dark:border-teal-800 dark:bg-teal-900/20'
              : 'rounded-xl border border-slate-200 bg-slate-50 px-3 py-3 dark:border-slate-700 dark:bg-slate-800'}
          >
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
              {message.role === 'assistant' ? 'Assistant' : 'You'}
            </p>
            <p className="mt-1 whitespace-pre-wrap text-sm leading-6 text-slate-800 dark:text-slate-100">{message.text}</p>
            {message.source ? (
              <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">Source: {message.source}</p>
            ) : null}
          </article>
        ))}
      </div>
    </section>
  );
}
