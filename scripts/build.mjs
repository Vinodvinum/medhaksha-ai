import { apiDir, pythonExe, runStep, webDir, webNextBin } from './monorepo.mjs';

await runStep(pythonExe, ['scripts/generate_schema_sql.py'], { cwd: apiDir });
await runStep(process.execPath, [webNextBin, 'build'], { cwd: webDir });