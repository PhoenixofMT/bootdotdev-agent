import os
from subprocess import CompletedProcess
from subprocess import run as sprun

from constants import TIMEOUT

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Execute Python files with optional arguments in a specified path relative to the working directory",
        "parameters": {
            "type": "object",
            "required": [
                "file_path",
            ],
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path of Python script to execute, relative to the working directory",
                },
                "args": {
                    "type": "array",
                    "items": "string",
                    "description": "Arguments passed to the Python script."
                }
            },
        },
    },
}

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath(
            [working_dir_abs, target_file]) == working_dir_abs
        target_dir = os.path.dirname(target_file)

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

    except Exception as e:
        return f'Error: {e}'

    command: list[str] = ["python3", target_file]

    if args is not None:
        command.extend(args)

    # subprocess.run(args, *, stdin=None, input=None, stdout=None, stderr=None, capture_output=False, shell=False, cwd=None, timeout=None, check=False, encoding=None, errors=None, text=None, env=None, universal_newlines=None, **other_popen_kwargs)

    try:
        result: CompletedProcess = sprun(
            command,
            capture_output=True,
            cwd=target_dir,
            timeout=TIMEOUT,
            text=True,
        )

        response: str = ""
        if (code := result.returncode != 0):
            response += f'Process exited with code {code}'
        if result.stdout or result.stderr:
            response += f'STDOUT:{result.stdout}'
            response += f'STDERR:{result.stderr}'
        else:
            response += 'No output produced'

    except Exception as e:
        return f"Error: executing Python file: {e}"

    return response
