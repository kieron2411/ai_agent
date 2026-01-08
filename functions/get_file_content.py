import os
from config import max_chars
from google.genai import types

def get_file_content(working_directory, file_path):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs

        if not valid_target_file:
            return f"Error: Cannot read \"{file_path}\" as it is outside the permitted working directory"
        
        if not os.path.isfile(target_file):
            return f"Error: File not found or is not a regular file: \"{target_file}\""
        
        with open(target_file, "r") as f:
            file_content_string = f.read(max_chars)
            if f.read(1):
                file_content_string += f"[...File \"{file_path}\" truncated at {max_chars} characters]"

        return file_content_string
    except Exception as e:
        return f"Error: reading file: {e}"
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads contents of a specified file",
    parameters=types.Schema(
        required=["file_path"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path for the file to be read, relative to the working directory",
            ),
        },
    ),
)