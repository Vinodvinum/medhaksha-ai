export type ExerciseTemplate = {
  id: string;
  label: string;
  instruction: string;
  language: 'python' | 'sql';
  starterCode: string;
  expectedKeywords: string[];
};

export const SQL_EXERCISES: ExerciseTemplate[] = [
  {
    id: 'sql-group-by',
    label: 'SQL: Group by department',
    instruction: 'Write a query to count employees by department using GROUP BY.',
    language: 'sql',
    starterCode: 'SELECT department, COUNT(*) AS employee_count\nFROM employees\nGROUP BY department;\n',
    expectedKeywords: ['select', 'from', 'group by', 'count'],
  },
  {
    id: 'sql-filter-kpi',
    label: 'SQL: Filter high-value orders',
    instruction: 'Filter orders where amount > 1000 and sort by amount descending.',
    language: 'sql',
    starterCode: 'SELECT order_id, amount\nFROM orders\nWHERE amount > 1000\nORDER BY amount DESC;\n',
    expectedKeywords: ['where', 'order by', 'desc'],
  },
];

export const PYTHON_EXERCISES: ExerciseTemplate[] = [
  {
    id: 'py-pandas-read',
    label: 'Python: Load CSV with Pandas',
    instruction: 'Load a CSV and print the first 5 rows using Pandas.',
    language: 'python',
    starterCode: 'import pandas as pd\n\ndf = pd.read_csv("sales.csv")\nprint(df.head())\n',
    expectedKeywords: ['import pandas as pd', 'read_csv', 'head'],
  },
  {
    id: 'py-clean-columns',
    label: 'Python: Normalize column names',
    instruction: 'Convert all column names to lowercase and replace spaces with underscores.',
    language: 'python',
    starterCode: 'import pandas as pd\n\ndf = pd.read_csv("sales.csv")\ndf.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]\nprint(df.columns)\n',
    expectedKeywords: ['columns', 'lower', 'replace'],
  },
];
