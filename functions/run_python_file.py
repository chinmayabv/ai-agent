import os
from google.genai import types

import subprocess

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs=os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python3",target_file]
        if args:
            command.extend(args)
        result=subprocess.run(command,capture_output=True,text=True,timeout=30)
        if result.stdout is None or result.stderr is None:
            return "No output produced"
        if result.stdout and result.stderr:
            return f"STDOUT: {result.stdout}\nSTDERR: {result.stderr}"
        if result.stderr:
            return f"STDERR: {result.stderr}"
        if result.stdout:
            return f"STDOUT: {result.stdout}"
    except subprocess.CalledProcessError as e:
        return f"Process exited with code {e.returncode}"
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file given a working directory and file path relative to the working directory and arguments to be passed to the python file to be executed",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="Working directory path to file which is to be executed, relative to the working directory (default is the working directory itself)",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file from the working directory to execute the file with given arguments",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Arguments to be passed to the python file that is to be executed",
            )
        },
        required=["file_path"]
    ),
)