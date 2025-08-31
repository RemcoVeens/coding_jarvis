import os
import sys

from dotenv import load_dotenv
from functions.get_files_info import available_functions, call_function
from google import genai
from google.genai import types

def main(user_prompt, verbose:bool=False):
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    system_prompt = """
    You are a helpful AI coding agent.

    When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

    - List files and directories
    - Read file contents
    - Execute Python files with optional arguments
    - Write or overwrite files

    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    loop_limit =20
    try:
        for i in range(0, loop_limit+1):
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt,
                ),
            )
            if response.text:
                print(response.text)
                break

            print("here")
            candidates = response.candidates
            assert candidates
            for cnt in candidates:
                if cnt.content:
                    messages.append(cnt.content)
            meta = response.usage_metadata
            assert meta
            if verbose:
                prompt_tokens= meta.prompt_token_count
                response_tokens = meta.candidates_tokens_details
                print(f"User prompt: {user_prompt}")
                print(f"Prompt tokens: {prompt_tokens}")
                print(f"Response tokens: {response_tokens}")
            print(response.text)

            for fc in response.function_calls:
                function_call_result = call_function(fc,verbose)
                res = function_call_result.parts[0].function_response.response
                if not res:
                    raise Exception()
                if verbose:
                    print(f"-> {res}")
            messages += types.Content(res, role="user")
    except Exception as e:
        print(f"error: {e}")



if __name__ == "__main__":
    if len(sys.argv) >=2:
        prompt = sys.argv[1]
        verbose = "--verbose" in sys.argv
        main(prompt, verbose)
    else:
        sys.exit(1)
