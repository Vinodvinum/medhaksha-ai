export type Course = {
  id: number;
  slug: string;
  title: string;
  description: string;
};

export type Module = {
  id: number;
  course_id: number;
  slug: string;
  title: string;
  description: string;
  order_index: number;
};

export type Lesson = {
  id: number;
  module_id: number;
  slug: string;
  title: string;
  content_md: string;
  lesson_type: string;
  order_index: number;
};

export type QuizQuestion = {
  id: number;
  quiz_id: number;
  lesson_id: number;
  question_text: string;
  options: string[];
  explanation: string;
};

export type ProgressSummary = {
  completed_lessons: number;
  average_completion_percentage: number;
};

export type CodeExecutionRequest = {
  language: 'python' | 'sql';
  code: string;
  exercise_id?: string;
  validate?: boolean;
  expected_keywords?: string[];
};

export type CodeExecutionResponse = {
  language: 'python' | 'sql';
  output: string;
  stdout?: string | null;
  stderr?: string | null;
  success: boolean;
  passed?: boolean | null;
  feedback: string;
  execution_type: 'run' | 'validate';
};

export type AssistantMode = 'doubt' | 'explain' | 'code' | 'debug';

export type AssistantRequest = {
  session_id?: number;
  lesson_id?: number;
  lesson_topic: string;
  question: string;
  mode: AssistantMode;
  code?: string;
};

export type AssistantResponse = {
  answer: string;
  source: string;
  session_id: number;
};
