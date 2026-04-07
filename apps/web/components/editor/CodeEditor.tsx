'use client';

import Editor from '@monaco-editor/react';
import { useState } from 'react';

export function CodeEditor({ language, initialCode }: { language: 'sql' | 'python'; initialCode: string }) {
  const [code, setCode] = useState(initialCode);

  return (
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-slate-950 dark:border-slate-800">
      <div className="flex items-center justify-between border-b border-slate-700 px-4 py-3 text-xs text-slate-300">
        <span className="uppercase tracking-[0.18em]">{language} editor</span>
        <span>{code.length} chars</span>
      </div>
      <Editor
        height="360px"
        language={language}
        theme="vs-dark"
        value={code}
        onChange={(value) => setCode(value ?? '')}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          wordWrap: 'on',
          automaticLayout: true,
        }}
      />
    </div>
  );
}
