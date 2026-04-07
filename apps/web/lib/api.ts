import type {
  AssistantRequest,
  AssistantResponse,
  CodeExecutionRequest,
  CodeExecutionResponse,
  Course,
  Lesson,
  Module,
  ProgressSummary,
  QuizQuestion,
} from '@/lib/types';

export const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';
const REQUEST_TIMEOUT_MS = 12000;
const CSRF_COOKIE_NAME = 'ct_csrf_token';
const CSRF_HEADER_NAME = 'X-CSRF-Token';

export class ApiError extends Error {
  status: number;
  body: string;

  constructor(message: string, status: number, body: string) {
    super(message);
    this.status = status;
    this.body = body;
  }
}

function wait(ms: number): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, ms);
  });
}

function shouldRetryStatus(status: number): boolean {
  return status === 429 || status >= 500;
}

function buildErrorMessage(status: number, body: string): string {
  try {
    const parsed = JSON.parse(body) as { detail?: string };
    if (parsed.detail) {
      return parsed.detail;
    }
  } catch {
    // no-op
  }
  return body || `Request failed: ${status}`;
}

function getCsrfTokenFromCookie(): string | null {
  if (typeof document === 'undefined') {
    return null;
  }

  const parts = document.cookie.split(';').map((part) => part.trim());
  const tokenPart = parts.find((part) => part.startsWith(`${CSRF_COOKIE_NAME}=`));
  if (!tokenPart) {
    return null;
  }
  return decodeURIComponent(tokenPart.split('=')[1] || '');
}

async function requestWithRetry(
  path: string,
  init: RequestInit,
  retries: number,
): Promise<Response> {
  let attempt = 0;

  while (true) {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

    try {
      const response = await fetch(`${API_BASE_URL}${path}`, {
        ...init,
        signal: controller.signal,
      });
      clearTimeout(timeout);

      if (!response.ok && shouldRetryStatus(response.status) && attempt < retries) {
        attempt += 1;
        await wait(200 * 2 ** attempt);
        continue;
      }

      return response;
    } catch (error) {
      clearTimeout(timeout);
      if (attempt >= retries) {
        throw error;
      }
      attempt += 1;
      await wait(200 * 2 ** attempt);
    }
  }
}

async function parseJson<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const text = await response.text();
    const message = buildErrorMessage(response.status, text);
    throw new ApiError(message, response.status, text);
  }
  return response.json() as Promise<T>;
}

export async function apiGet<T>(path: string, token?: string | null): Promise<T> {
  const response = await requestWithRetry(path, {
    headers: {
      Accept: 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    credentials: 'include',
    cache: 'no-store',
  }, 2);

  return parseJson<T>(response);
}

export async function apiPost<T>(path: string, body: unknown, token?: string | null): Promise<T> {
  const csrfToken = getCsrfTokenFromCookie();
  const response = await requestWithRetry(path, {
    method: 'POST',
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
      ...(csrfToken ? { [CSRF_HEADER_NAME]: csrfToken } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    credentials: 'include',
    body: JSON.stringify(body),
  }, 1);

  return parseJson<T>(response);
}

export async function fetchAuthSession(): Promise<{ id: number; email: string; full_name: string; role: string }> {
  return apiGet('/api/auth/session');
}

export async function fetchCourses(): Promise<Course[]> {
  return apiGet<Course[]>('/api/courses/courses');
}

export async function fetchModules(courseId: number): Promise<Module[]> {
  return apiGet<Module[]>(`/api/courses/courses/${courseId}/modules`);
}

export async function fetchLessons(moduleId: number): Promise<Lesson[]> {
  return apiGet<Lesson[]>(`/api/courses/modules/${moduleId}/lessons`);
}

export async function fetchLessonQuizzes(lessonId: number): Promise<QuizQuestion[]> {
  return apiGet<QuizQuestion[]>(`/api/quizzes/lessons/${lessonId}`);
}

export async function submitQuizAnswer(
  questionId: number,
  answer: string,
  token: string | null,
): Promise<{ question_id: number; is_correct: boolean; feedback: string }> {
  return apiPost('/api/quizzes/submit', { question_id: questionId, answer }, token);
}

export async function login(
  email: string,
  password: string,
): Promise<{ access_token: string; token_type: string; csrf_token?: string | null }> {
  return apiPost('/api/auth/login', { email, password });
}

export async function signup(email: string, full_name: string, password: string): Promise<{ id: number }> {
  return apiPost('/api/auth/register', { email, full_name, password });
}

export async function logout(): Promise<{ status: string }> {
  return apiPost('/api/auth/logout', {});
}

export async function fetchProgress(token: string | null): Promise<ProgressSummary> {
  return apiGet<ProgressSummary>('/api/progress/me', token);
}

export async function runCodeExecution(
  payload: CodeExecutionRequest,
  token: string | null,
): Promise<CodeExecutionResponse> {
  return apiPost<CodeExecutionResponse>('/api/code/run', payload, token);
}

export async function askAssistant(
  payload: AssistantRequest,
  token?: string | null,
): Promise<AssistantResponse> {
  return apiPost<AssistantResponse>('/api/assistant/chat', payload, token ?? null);
}

export async function askAssistantStream(
  payload: AssistantRequest,
  handlers: {
    onToken: (delta: string) => void;
    onDone: (response: AssistantResponse) => void;
    onError: (message: string) => void;
  },
): Promise<void> {
  const csrfToken = getCsrfTokenFromCookie();
  const response = await fetch(`${API_BASE_URL}/api/assistant/chat/stream`, {
    method: 'POST',
    headers: {
      Accept: 'text/event-stream',
      'Content-Type': 'application/json',
      ...(csrfToken ? { [CSRF_HEADER_NAME]: csrfToken } : {}),
    },
    credentials: 'include',
    body: JSON.stringify(payload),
  });

  if (!response.ok || !response.body) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { value, done } = await reader.read();
    if (done) {
      break;
    }

    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split('\n\n');
    buffer = events.pop() ?? '';

    for (const eventBlock of events) {
      const lines = eventBlock.split('\n');
      const event = lines.find((line) => line.startsWith('event:'))?.slice(6).trim() ?? 'message';
      const dataLine = lines.find((line) => line.startsWith('data:'))?.slice(5).trim();
      if (!dataLine) {
        continue;
      }

      let parsed: Record<string, unknown>;
      try {
        parsed = JSON.parse(dataLine) as Record<string, unknown>;
      } catch {
        continue;
      }

      if (event === 'token') {
        const delta = typeof parsed.delta === 'string' ? parsed.delta : '';
        if (delta) {
          handlers.onToken(delta);
        }
      }

      if (event === 'done') {
        handlers.onDone(parsed as unknown as AssistantResponse);
      }

      if (event === 'error') {
        handlers.onError(typeof parsed.detail === 'string' ? parsed.detail : 'Assistant stream failed.');
      }
    }
  }
}
