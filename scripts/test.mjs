import path from 'node:path';

import { apiDir, pythonExe, runStep, webDir } from './monorepo.mjs';

await runStep(pythonExe, ['scripts/check_migration_drift.py'], { cwd: apiDir });
await runStep(pythonExe, ['scripts/test_migrations.py'], { cwd: apiDir });
await runStep(pythonExe, ['scripts/validate_curriculum.py'], { cwd: apiDir });
await runStep(pythonExe, ['-m', 'pytest'], { cwd: apiDir });
await runStep(process.execPath, [path.join(webDir, 'node_modules', 'vitest', 'vitest.mjs'), 'run'], { cwd: webDir });