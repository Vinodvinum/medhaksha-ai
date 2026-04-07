'use client';

import Editor from '@monaco-editor/react';
import { useEffect, useMemo, useState } from 'react';

import { runCodeExecution } from '@/lib/api';
import type { LearningState } from '@/store/useLearningStore';
import { useLearningStore } from '@/store/useLearningStore';

type ExerciseTemplate = {
  id: string;
  label: string;
  instruction: string;
  language: 'python' | 'sql';
  starterCode: string;
  expectedKeywords: string[];
};

type DraftStatus = 'saved' | 'unsaved';

type RunSummary = {
  action: 'run' | 'validate';
  success: boolean;
  message: string;
  timestamp: string;
};

function draftStorageKey(lessonId: number, exerciseId: string): string {
  return `medhaksha:draft:${lessonId}:${exerciseId}`;
}

export function InteractiveCodeEditor({ lessonId, exercises }: { lessonId: number; exercises: ExerciseTemplate[] }) {
  const token = useLearningStore((state: LearningState) => state.token);
  const defaultExercise = exercises[0];

  const [selectedExerciseId, setSelectedExerciseId] = useState(defaultExercise.id);
  const [language, setLanguage] = useState<'python' | 'sql'>(defaultExercise.language);
  const [code, setCode] = useState(defaultExercise.starterCode);
  const [consoleOutput, setConsoleOutput] = useState('Console ready. Click Run Code to execute.');
  const [validationOutput, setValidationOutput] = useState('');
  const [isRunning, setIsRunning] = useState(false);
  const [draftStatus, setDraftStatus] = useState<DraftStatus>('saved');
  const [lastRun, setLastRun] = useState<RunSummary | null>(null);
  const [lastSavedAt, setLastSavedAt] = useState<string>('');

  const selectedExercise = useMemo(
    () => exercises.find((exercise) => exercise.id === selectedExerciseId) ?? defaultExercise,
    [defaultExercise, exercises, selectedExerciseId],
  );

  const activeDraftKey = useMemo(
    () => draftStorageKey(lessonId, selectedExercise.id),
    [lessonId, selectedExercise.id],
  );

  useEffect(() => {
    if (typeof window === 'undefined') {
      return;
    }

    const storedDraft = window.localStorage.getItem(activeDraftKey);
    if (storedDraft !== null) {
      setCode(storedDraft);
    } else {
      setCode(selectedExercise.starterCode);
    }
    setDraftStatus('saved');
  }, [activeDraftKey, selectedExercise.starterCode]);

  useEffect(() => {
    if (typeof window === 'undefined') {
      return;
    }

    const timeout = window.setTimeout(() => {
      window.localStorage.setItem(activeDraftKey, code);
      setDraftStatus('saved');
      setLastSavedAt(new Date().toLocaleTimeString());
    }, 300);

    return () => {
      window.clearTimeout(timeout);
    };
  }, [activeDraftKey, code]);

  const handleExerciseChange = (exerciseId: string) => {
    const exercise = exercises.find((item) => item.id === exerciseId);
    if (!exercise) {
      return;
    }
    setSelectedExerciseId(exercise.id);
    setLanguage(exercise.language);
    setConsoleOutput('Exercise preloaded. Click Run Code to execute.');
    setValidationOutput('');
    setDraftStatus('saved');
  };

  const handleCodeChange = (value: string) => {
    setCode(value);
    setDraftStatus('unsaved');
  };

  const resetCode = () => {
    if (typeof window !== 'undefined') {
      window.localStorage.removeItem(activeDraftKey);
    }
    setCode(selectedExercise.starterCode);
    setDraftStatus('saved');
    setLastRun({
      action: 'run',
      success: true,
      message: 'Code reset to the starter template.',
      timestamp: new Date().toLocaleTimeString(),
    });
  };

  const runCode = async () => {
    setIsRunning(true);
    try {
      const result = await runCodeExecution(
        {
          language,
          code,
          exercise_id: selectedExercise.id,
          validate: false,
          expected_keywords: selectedExercise.expectedKeywords,
        },
        token,
      );
      setConsoleOutput(result.output);
      setValidationOutput(result.feedback);
      setLastRun({
        action: 'run',
        success: result.success,
        message: result.feedback,
        timestamp: new Date().toLocaleTimeString(),
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Execution failed.';
      setConsoleOutput(message);
      setLastRun({
        action: 'run',
        success: false,
        message,
        timestamp: new Date().toLocaleTimeString(),
      });
    } finally {
      setIsRunning(false);
    }
  };

  const validateAnswer = async () => {
    setIsRunning(true);
    try {
      const result = await runCodeExecution(
        {
          language,
          code,
          exercise_id: selectedExercise.id,
          validate: true,
          expected_keywords: selectedExercise.expectedKeywords,
        },
        token,
      );

      setConsoleOutput(result.output);
      setValidationOutput(result.feedback);
      setLastRun({
        action: 'validate',
        success: Boolean(result.passed),
        message: result.feedback,
        timestamp: new Date().toLocaleTimeString(),
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Validation failed.';
      setValidationOutput(message);
      setLastRun({
        action: 'validate',
        success: false,
        message,
        timestamp: new Date().toLocaleTimeString(),
      });
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <section className="grid gap-4 rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
      <div className="grid gap-3 md:grid-cols-[1fr_auto] md:items-end">
        <div className="grid gap-2">
          <label className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500 dark:text-slate-400">
            Exercise
          </label>
          <select
            value={selectedExerciseId}
            onChange={(event) => handleExerciseChange(event.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-100"
          >
            {exercises.map((exercise) => (
              <option key={exercise.id} value={exercise.id}>
                {exercise.label}
              </option>
            ))}
          </select>
        </div>

        <div className="grid gap-2">
          <label className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500 dark:text-slate-400">
            Language
          </label>
          <div className="flex gap-2">
            {(['python', 'sql'] as const).map((lang) => (
              <button
                key={lang}
                type="button"
                onClick={() => setLanguage(lang)}
                className={language === lang
                  ? 'rounded-xl bg-teal-600 px-3 py-2 text-xs font-semibold uppercase tracking-[0.16em] text-white'
                  : 'rounded-xl border border-slate-300 px-3 py-2 text-xs font-semibold uppercase tracking-[0.16em] text-slate-600 dark:border-slate-700 dark:text-slate-300'}
              >
                {lang}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm leading-6 text-slate-700 dark:border-slate-800 dark:bg-slate-800/60 dark:text-slate-300">
        <p className="font-semibold text-slate-900 dark:text-slate-100">Task</p>
        <p className="mt-1">{selectedExercise.instruction}</p>
        <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">
          Draft status: <span className={draftStatus === 'saved' ? 'text-emerald-600 dark:text-emerald-400' : 'text-amber-600 dark:text-amber-400'}>{draftStatus}</span>
          {lastSavedAt ? ` at ${lastSavedAt}` : ''}
        </p>
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-slate-950 dark:border-slate-800">
        <Editor
          height="360px"
          language={language}
          theme="vs-dark"
          value={code}
          onChange={(value) => handleCodeChange(value ?? '')}
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            wordWrap: 'on',
            automaticLayout: true,
          }}
        />
      </div>

      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={runCode}
          disabled={isRunning}
          className="rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-indigo-500 disabled:opacity-60"
        >
          {isRunning ? 'Running...' : 'Run Code'}
        </button>
        <button
          type="button"
          onClick={validateAnswer}
          disabled={isRunning}
          className="rounded-xl bg-teal-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-teal-500 disabled:opacity-60"
        >
          Validate Answer
        </button>
        <button
          type="button"
          onClick={resetCode}
          disabled={isRunning}
          className="rounded-xl border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-50 disabled:opacity-60 dark:border-slate-700 dark:text-slate-200 dark:hover:bg-slate-800"
        >
          Reset Code
        </button>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-slate-50 p-3 text-sm dark:border-slate-800 dark:bg-slate-800/60">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500 dark:text-slate-400">Last Run Result</p>
        {lastRun ? (
          <p className="mt-2 text-slate-700 dark:text-slate-200">
            [{lastRun.timestamp}] {lastRun.action === 'run' ? 'Run' : 'Validate'}: {lastRun.success ? 'success' : 'failed'} - {lastRun.message}
          </p>
        ) : (
          <p className="mt-2 text-slate-600 dark:text-slate-300">No execution yet for this lesson.</p>
        )}
      </div>

      <div className="grid gap-3 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-800/60">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500 dark:text-slate-400">Output Console</p>
          <pre className="mt-2 overflow-x-auto whitespace-pre-wrap text-sm text-slate-700 dark:text-slate-200">{consoleOutput}</pre>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-800/60">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500 dark:text-slate-400">Validation</p>
          <p className="mt-2 whitespace-pre-wrap text-sm text-slate-700 dark:text-slate-200">
            {validationOutput || 'Validation results will appear here.'}
          </p>
        </div>
      </div>
    </section>
  );
}
