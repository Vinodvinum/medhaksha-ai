import { apiDir, pythonExe, runStep, webDir, webEslintBin } from './monorepo.mjs';

await runStep(pythonExe, ['-m', 'compileall', 'app'], { cwd: apiDir });
await runStep(process.execPath, [webEslintBin, '.'], {
  cwd: webDir,
  env: { ESLINT_USE_FLAT_CONFIG: 'false' },
});