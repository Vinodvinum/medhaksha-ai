import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const scriptDir = path.dirname(fileURLToPath(import.meta.url));

export const repoRoot = path.resolve(scriptDir, '..');
export const apiDir = path.join(repoRoot, 'apps', 'api');
export const webDir = path.join(repoRoot, 'apps', 'web');
export const webNextBin = path.join(webDir, 'node_modules', 'next', 'dist', 'bin', 'next');
export const webEslintBin = path.join(webDir, 'node_modules', 'eslint', 'bin', 'eslint.js');

const pythonCandidates = [
  path.join(repoRoot, '.venv', 'Scripts', 'python.exe'),
  path.join(repoRoot, '.venv', 'bin', 'python'),
  'python',
];

export const pythonExe = pythonCandidates.find((candidate) => candidate === 'python' || existsSync(candidate)) ?? 'python';

export function runStep(command, args, options = {}) {
  const { cwd = repoRoot, env = {} } = options;

  return new Promise((resolve, reject) => {
    const child = spawn(command, args, {
      cwd,
      env: { ...process.env, ...env },
      shell: false,
      stdio: 'inherit',
    });

    child.on('error', reject);
    child.on('exit', (code, signal) => {
      if (code === 0) {
        resolve();
        return;
      }

      const reason = signal ? `signal ${signal}` : `exit code ${code ?? 'unknown'}`;
      reject(new Error(`${command} ${args.join(' ')} failed with ${reason}`));
    });
  });
}