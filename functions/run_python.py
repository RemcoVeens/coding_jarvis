import re
from pathlib import Path
import subprocess

def run_python_file(working_directory, file_path, args=[]):
    abs_work_dir = Path(working_directory).resolve()
    full_path = (Path(working_directory) / file_path).resolve()
    if str(abs_work_dir) not in str(full_path):
        print(f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory')
        return

    if not full_path.exists():
        print(f'Error: File "{file_path}" not found.')
        return
    if not full_path.suffix == ".py":
        print(f'Error: "{file_path}" is not a Python file.')

    # print(["python", str(full_path)] +args)
    try:
        result = subprocess.run(
            (["python", str(full_path)] +args),
            timeout=30,
            capture_output=True,
            cwd=working_directory,
        )
    except Exception as e:
        print(f"Error: executing Python file: {e}")
        return

    stdout = result.stdout.decode('utf-8')
    print(f"STDOUT: \n{stdout}")
    if not stdout:
        print("No output produced.")
    errors = result.stderr.decode('utf-8')
    print(f"STDERR: \n{errors}")
    if returncode := result.returncode:
        print(f"Process exited with code {returncode}")
