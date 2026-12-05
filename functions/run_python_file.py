import os
import subprocess
import sys


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a Python file relative to the working directory",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the Python file to execute, relative to the working directory",
                },
                "args": {
                    "type": "array",
                    "description": "Arguments to pass to the Python file",
                    "items": {
                        "type": "string",
                    },
                },
            },
            "required": ["file_path"],
        },
    },
}

# schema_run_python_file = {
#     "type": "function",
#     "function": {
#         "name": "run_python_file",
#         "description": "Executes a specified Python file within the working directory and returns its output",
#         "parameters": {
#             "type": "object",
#             "properties": {
#                 "file_path": {
#                     "type": "string",
#                     "description": "Path to the Python file to run, relative to the working directory",
#                 },
#                 "args": {
#                     "type": "array",
#                     "items": {"type": "string"},
#                     "description": "Optional list of arguments to pass to the Python script",
#                 },
#             },
#             "required": ["file_path"],
#         },
#     },
# }

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:

    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))
    
        if os.path.commonpath([abs_working_dir, target_file_path]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not target_file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        
        command = [sys.executable, target_file_path]
        if args:
            command.extend(args)
        

        #completed = subprocess.run(command, capture_output=True, cwd=abs_working_dir, text=True, timeout=30  )
        
        
        #if completed.returncode != 0:
            #return "Process exited with code X"
        #if not completed.stdout and not completed.stderr:
            #return "No output produced"
        
        #if completed.stdout:
            #return f"STDOUT:{completed.stdout}"
        #if completed.stderr:
            #return f"STDERR:{completed.stderr}"

        result = subprocess.run(
            command,
            cwd=abs_working_dir,
            capture_output=True,
            text=True,
            timeout=30,
        )

        output: list[str] = []
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
        if not result.stdout and not result.stderr:
            output.append("No output produced")
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr}")
        return "\n".join(output)



    except Exception as e:
        return f"Error: executing Python file: {e}"





# result = run_python_file("calculator", "main.py")
# print("Here is the info about: ", result)



