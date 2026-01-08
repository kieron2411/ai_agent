import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_file:
            return f"Error: Cannot execute \"{file_path}\" as it is outside the permitted working directory"
        
        if not os.path.isfile(target_file):
            return f"Error: \"{file_path}\" does not exist or is not a regular file"
        
        if not file_path.endswith(".py"):
            return f"Error: \"{file_path}\" is not a Python file"
        
        command = ["python", target_file]
        if args:
            command.extend(args)

        completed_output = subprocess.run(command, capture_output=True, text=True, timeout=30)
        output_string = ""
        
        if completed_output.returncode != 0:
            output_string += f"Process exited with code {completed_output.returncode}"
        
        if not (completed_output.stdout or completed_output.stderr):
            output_string += "No output produced"
        
        output_string += f"STDOUT: {completed_output.stdout}\n"
        output_string += f"STDERR: {completed_output.stderr}"

        return output_string

    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Exectute Python files with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path for the file to be exectuted, relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional list of arguments to pass to the Python script",
            ),
        },
        required=["file_path"],
    ),
)