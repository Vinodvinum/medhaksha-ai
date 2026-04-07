import json
import logging
import os
import shutil
import subprocess
import tempfile
import textwrap
from dataclasses import dataclass
from typing import Sequence

from app.core.config import get_settings
from app.schemas.code_execution import CodeExecutionRequest, CodeExecutionResponse

try:
    import resource  # type: ignore
except ImportError:  # pragma: no cover - not available on Windows
    resource = None


logger = logging.getLogger(__name__)
settings = get_settings()


@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    success: bool
    timed_out: bool = False


def _truncate(text: str) -> str:
    if len(text) <= settings.code_execution_max_output_chars:
        return text
    return text[: settings.code_execution_max_output_chars] + '\n...output truncated...'


def _format_output(stdout: str, stderr: str) -> str:
    if stdout and stderr:
        return f'STDOUT:\n{stdout}\n\nSTDERR:\n{stderr}'
    if stdout:
        return stdout
    if stderr:
        return stderr
    return '(no output)'


def _coerce_stream_text(value: object) -> str:
    if value is None:
        return ''
    if isinstance(value, str):
        return value
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode(errors='replace')
    if isinstance(value, memoryview):
        return value.tobytes().decode(errors='replace')
    return str(value)


def _evaluate_validation(payload: CodeExecutionRequest) -> tuple[bool | None, str]:
    if not payload.should_validate:
        return None, 'Execution completed.'

    source = payload.code.lower()
    missing = [keyword for keyword in payload.expected_keywords if keyword.lower() not in source]
    passed = len(missing) == 0
    feedback = (
        'Great work. Your solution matches exercise expectations.'
        if passed
        else f'Missing required concepts: {", ".join(missing)}'
    )
    return passed, feedback


def _docker_available() -> bool:
    return shutil.which('docker') is not None


def _run_process(command: Sequence[str], working_dir: str | None = None) -> ExecutionResult:
    timeout_seconds = max(settings.code_execution_timeout_seconds, 1)

    def _limit_memory() -> None:
        if resource is None:
            return
        limit_bytes = max(settings.code_execution_memory_mb, 32) * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (limit_bytes, limit_bytes))  # type: ignore[attr-defined]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            cwd=working_dir,
            env={'PATH': os.environ.get('PATH', '')},
            preexec_fn=_limit_memory if resource is not None else None,
        )
        stdout = _truncate(completed.stdout or '')
        stderr = _truncate(completed.stderr or '')
        return ExecutionResult(
            stdout=stdout,
            stderr=stderr,
            success=completed.returncode == 0,
            timed_out=False,
        )
    except subprocess.TimeoutExpired as exc:
        timeout_stdout = _coerce_stream_text(exc.stdout)
        timeout_stderr = _coerce_stream_text(exc.stderr)
        return ExecutionResult(
            stdout=_truncate(timeout_stdout),
            stderr=_truncate(timeout_stderr + f'\nExecution timed out after {timeout_seconds}s.'),
            success=False,
            timed_out=True,
        )


def _execute_python_docker(code: str) -> ExecutionResult:
    with tempfile.TemporaryDirectory(prefix='exec_py_') as temp_dir:
        script_path = os.path.join(temp_dir, 'main.py')
        with open(script_path, 'w', encoding='utf-8') as handle:
            handle.write(code)

        command = [
            'docker',
            'run',
            '--rm',
            '--network',
            'none',
            '--cpus',
            '0.50',
            '--memory',
            f'{max(settings.code_execution_memory_mb, 32)}m',
            '--pids-limit',
            '64',
            '--security-opt',
            'no-new-privileges',
            '--read-only',
            '--tmpfs',
            '/tmp:rw,noexec,nosuid,size=64m',
            '--mount',
            f'type=bind,src={temp_dir},dst=/workspace,readonly',
            'python:3.12-alpine',
            'python',
            '-I',
            '/workspace/main.py',
        ]
        return _run_process(command)


def _execute_python_subprocess(code: str) -> ExecutionResult:
    with tempfile.TemporaryDirectory(prefix='exec_py_') as temp_dir:
        script_path = os.path.join(temp_dir, 'main.py')
        with open(script_path, 'w', encoding='utf-8') as handle:
            handle.write(code)

        python_executable = shutil.which('python') or 'python'
        command = [python_executable, '-I', '-S', '-u', script_path]
        return _run_process(command, working_dir=temp_dir)


def _execute_sql_subprocess(code: str) -> ExecutionResult:
    banned_tokens = ['attach', 'detach', 'pragma', 'load_extension', 'vacuum']
    lowered = code.lower()
    for token in banned_tokens:
        if token in lowered:
            return ExecutionResult(
                stdout='',
                stderr=f'Blocked unsafe SQL keyword: {token}',
                success=False,
                timed_out=False,
            )

    wrapper = textwrap.dedent(
        """
        import json
        import sqlite3
        import sys

        sql = sys.stdin.read()
        conn = sqlite3.connect(':memory:')
        conn.enable_load_extension(False)
        cur = conn.cursor()
        out = []
        for statement in [s.strip() for s in sql.split(';') if s.strip()]:
            cur.execute(statement)
            if statement.lower().startswith('select'):
                rows = cur.fetchmany(200)
                out.append({'statement': statement, 'rows': rows})
            else:
                conn.commit()
                out.append({'statement': statement, 'rows_affected': cur.rowcount})
        print(json.dumps(out))
        """
    ).strip()

    python_executable = shutil.which('python') or 'python'
    timeout_seconds = max(settings.code_execution_timeout_seconds, 1)
    try:
        completed = subprocess.run(
            [python_executable, '-I', '-S', '-u', '-c', wrapper],
            input=code,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            env={'PATH': os.environ.get('PATH', '')},
        )
        if completed.returncode != 0:
            return ExecutionResult(stdout='', stderr=_truncate(completed.stderr or 'SQL execution failed.'), success=False)

        pretty = json.dumps(json.loads(completed.stdout or '[]'), indent=2)
        return ExecutionResult(stdout=_truncate(pretty), stderr='', success=True)
    except subprocess.TimeoutExpired as exc:
        timeout_stderr = _coerce_stream_text(exc.stderr)
        return ExecutionResult(
            stdout='',
            stderr=_truncate(timeout_stderr + f'\nExecution timed out after {timeout_seconds}s.'),
            success=False,
            timed_out=True,
        )
    except json.JSONDecodeError:
        return ExecutionResult(stdout='', stderr='SQL engine returned malformed output.', success=False)


def _execute_sql_docker(code: str) -> ExecutionResult:
    banned_tokens = ['attach', 'detach', 'pragma', 'load_extension', 'vacuum']
    lowered = code.lower()
    for token in banned_tokens:
        if token in lowered:
            return ExecutionResult(
                stdout='',
                stderr=f'Blocked unsafe SQL keyword: {token}',
                success=False,
                timed_out=False,
            )

    with tempfile.TemporaryDirectory(prefix='exec_sql_') as temp_dir:
        sql_path = os.path.join(temp_dir, 'query.sql')
        runner_path = os.path.join(temp_dir, 'runner.py')

        with open(sql_path, 'w', encoding='utf-8') as handle:
            handle.write(code)

        runner_code = textwrap.dedent(
            """
            import json
            import sqlite3

            with open('/workspace/query.sql', 'r', encoding='utf-8') as handle:
                sql = handle.read()

            conn = sqlite3.connect(':memory:')
            conn.enable_load_extension(False)
            cur = conn.cursor()

            out = []
            for statement in [s.strip() for s in sql.split(';') if s.strip()]:
                cur.execute(statement)
                if statement.lower().startswith('select'):
                    rows = cur.fetchmany(200)
                    out.append({'statement': statement, 'rows': rows})
                else:
                    conn.commit()
                    out.append({'statement': statement, 'rows_affected': cur.rowcount})

            print(json.dumps(out))
            """
        ).strip()
        with open(runner_path, 'w', encoding='utf-8') as handle:
            handle.write(runner_code)

        command = [
            'docker',
            'run',
            '--rm',
            '--network',
            'none',
            '--cpus',
            '0.50',
            '--memory',
            f'{max(settings.code_execution_memory_mb, 32)}m',
            '--pids-limit',
            '64',
            '--security-opt',
            'no-new-privileges',
            '--read-only',
            '--tmpfs',
            '/tmp:rw,noexec,nosuid,size=64m',
            '--mount',
            f'type=bind,src={temp_dir},dst=/workspace,readonly',
            'python:3.12-alpine',
            'python',
            '-I',
            '/workspace/runner.py',
        ]
        result = _run_process(command)
        if not result.success:
            return result

        try:
            pretty = json.dumps(json.loads(result.stdout or '[]'), indent=2)
            return ExecutionResult(stdout=_truncate(pretty), stderr='', success=True)
        except json.JSONDecodeError:
            return ExecutionResult(stdout='', stderr='SQL engine returned malformed output.', success=False)


def _execute_sql(code: str) -> ExecutionResult:
    backend = settings.code_execution_backend.lower().strip()
    docker_enabled = backend in {'docker', 'auto'}

    if docker_enabled and _docker_available():
        logger.info('Executing SQL in Docker sandbox.')
        return _execute_sql_docker(code)

    if backend == 'docker' and not _docker_available():
        logger.error('Docker backend requested but docker is not installed.')
        return ExecutionResult(
            stdout='',
            stderr='Secure execution backend unavailable: Docker is required but not installed.',
            success=False,
        )

    if settings.code_execution_allow_subprocess_fallback:
        logger.warning('Using subprocess fallback for SQL execution; enable Docker in production.')
        return _execute_sql_subprocess(code)

    logger.error('No secure backend available for SQL execution.')
    return ExecutionResult(
        stdout='',
        stderr='No secure execution backend available. Configure Docker or enable subprocess fallback.',
        success=False,
    )


def _execute_python(code: str) -> ExecutionResult:
    backend = settings.code_execution_backend.lower().strip()
    docker_enabled = backend in {'docker', 'auto'}

    if docker_enabled and _docker_available():
        logger.info('Executing Python code in Docker sandbox.')
        return _execute_python_docker(code)

    if backend == 'docker' and not _docker_available():
        logger.error('Docker backend requested but docker is not installed.')
        return ExecutionResult(
            stdout='',
            stderr='Secure execution backend unavailable: Docker is required but not installed.',
            success=False,
        )

    if settings.code_execution_allow_subprocess_fallback:
        logger.warning('Using subprocess fallback for Python execution; enable Docker in production.')
        return _execute_python_subprocess(code)

    logger.error('No secure backend available for Python execution.')
    return ExecutionResult(
        stdout='',
        stderr='No secure execution backend available. Configure Docker or enable subprocess fallback.',
        success=False,
    )


def execute_code(payload: CodeExecutionRequest) -> CodeExecutionResponse:
    logger.info(
        'Code execution requested: language=%s validate=%s timeout=%ss memory=%sMB',
        payload.language,
        payload.should_validate,
        settings.code_execution_timeout_seconds,
        settings.code_execution_memory_mb,
    )

    try:
        if payload.language == 'python':
            result = _execute_python(payload.code)
        else:
            result = _execute_sql(payload.code)

        passed, feedback = _evaluate_validation(payload)
        if result.timed_out:
            feedback = 'Execution timed out. Please optimize or reduce the workload.'

        output = _format_output(result.stdout, result.stderr)
        if not result.success and not result.timed_out and passed is None:
            feedback = 'Execution failed. Check stderr for details.'

        return CodeExecutionResponse(
            language=payload.language,
            output=output,
            stdout=result.stdout,
            stderr=result.stderr,
            success=result.success,
            passed=passed,
            feedback=feedback,
            execution_type='validate' if payload.should_validate else 'run',
        )
    except Exception as exc:  # pragma: no cover - defensive fallback
        logger.exception('Unexpected code execution error: %s', exc)
        return CodeExecutionResponse(
            language=payload.language,
            output='Internal execution error.',
            stdout='',
            stderr='Internal execution error.',
            success=False,
            passed=None,
            feedback='Execution service encountered an internal error.',
            execution_type='validate' if payload.should_validate else 'run',
        )
