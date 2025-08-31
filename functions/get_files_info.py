from pathlib import Path
from google.genai import types
from functions import config
from functions.run_python import run_python_file

def get_files_info(working_directory:str, directory="."):
    abs_work_dir = Path(working_directory).resolve()
    full_path = (Path(working_directory) / directory).resolve()
    dir = "current" if directory == "." else directory
    print(f"Result for {dir} directory:")
    if str(abs_work_dir) not in str(full_path):
        print(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
        return

    if not Path(full_path).is_dir():
        print(f'Error: "{full_path}" is not a directory')
        return

    for obj in full_path.iterdir():
        print(f"- {obj.name}: file_size={obj.stat().st_size} bytes, is_dir={obj.is_dir()}")

def get_file_content(working_directory, file_path):
    abs_work_dir = Path(working_directory).resolve()
    full_path = (Path(working_directory) / file_path).resolve()
    if str(abs_work_dir) not in str(full_path):
        print(f'Error: Cannot read "{file_path}" as it is outside the permitted working directory')
        return

    if not Path(full_path).is_file():
        print(f'Error: File not found or is not a regular file: "{file_path}"')
        return

    try:
        with open(full_path, "r") as f:
            file_content_string = f.read(config.MAX_CHARS)
        print(file_content_string)
    except Exception as e:
        print(f"ERROR: {e}")

def write_file(working_directory, file_path, content):
    abs_work_dir = Path(working_directory).resolve()
    full_path = (Path(working_directory) / file_path).resolve()
    if str(abs_work_dir) not in str(full_path):
        print(f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory')
        return

    try:
        with open(full_path, "w") as f:
            f.write(content)
        print(f'Successfully wrote to "{file_path}" ({len(content)} characters written)')
    except Exception as e:
        print(f"ERROR: {e}")

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="list the content of the file that's specified constraind to the working_directory. If not provided, lists files in the working directory itself.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="the filepath of the file you are about to open constraind to the working_director",
            ),
        }
    )
)
schema_run_python_file = types.FunctionDeclaration(
   name="run_python_file",
   description="execute a python file. constrained to the working directory. if provided, adds arguments to the call",
   parameters=types.Schema(
       type=types.Type.OBJECT,
       properties={
           "file_path": types.Schema(
               type=types.Type.STRING,
               description="the filepath of the file you are about to open constraind to the working_director",
           ),
           "args": types.Schema(
               type=types.Type.ARRAY,
               items=types.Schema(
                   type=types.Type.STRING
               ),
               description="arguments to be added to the execution of the python file"
           )
       }
   )
)
schema_write_file = types.FunctionDeclaration(
   name="write_file",
   description="write to a file. if it does not exist, it will be created. if it does exist, it overwrites it's current content",
   parameters=types.Schema(
       type=types.Type.OBJECT,
       properties={
           "file_path": types.Schema(
               type=types.Type.STRING,
               description="the filepath of the file you are about to write to, creating the file if it did not excist, constraind to the working_director",
           ),
           "content": types.Schema(
               type=types.Type.STRING,
               description="this is the content that is about to be put into the file"
           )
       }
   )
)


available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
    ]
)

def call_function(function_call_part:types.FunctionCall, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(print(f" - Calling function: {function_call_part.name}"))
    working_directory = "calculator"
    # callable_function = globals()[function_call_part.name]
    # callable_function(working_directory, **function_call_part.args)
    function_name = function_call_part.name
    assert function_name
    afn =[fd.name for fd in available_functions.function_declarations]
    if function_name not in afn:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    func = globals()[function_name]
    function_result = func(working_directory, **function_call_part.args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )
