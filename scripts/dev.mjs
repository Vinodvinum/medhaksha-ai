import { spawn } from 'node:child_process';

import { apiDir, pythonExe, webDir, webNextBin } from './monorepo.mjs';

const services = [
  {
    name: 'api',
    command: pythonExe,
    args: ['-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000', '--reload'],
    cwd: apiDir,
  },
  {
    name: 'web',
    command: process.execPath,
    args: [webNextBin, 'dev', '--port', '3000'],
    cwd: webDir,
  },
];

let shuttingDown = false;
const children = [];

function stopAll(exitCode = 0) {
  if (shuttingDown) {
    return;
  }

  shuttingDown = true;

  for (const child of children) {
    if (!child.killed) {
      child.kill();
    }
  }

  process.exit(exitCode);
}

for (const service of services) {
  const child = spawn(service.command, service.args, {
    cwd: service.cwd,
    env: process.env,
    shell: false,
    stdio: 'inherit',
  });

  children.push(child);

  child.on('exit', (code, signal) => {
    if (shuttingDown) {
      return;
    }

    const reason = signal ? `signal ${signal}` : `exit code ${code ?? 'unknown'}`;
    console.error(`${service.name} exited with ${reason}`);
    stopAll(code ?? 1);
  });
}

process.on('SIGINT', () => stopAll(0));
process.on('SIGTERM', () => stopAll(0));