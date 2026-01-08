import os
import argparse
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

if api_key == None:
    raise RuntimeError("API key not found")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=args.prompt)])]

completed = False
for _ in range(20):
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt),
    )
    response_metadata = response.usage_metadata

    if response_metadata == None:
        raise RuntimeError("Failed API request")
    
    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    prompt_tokens = response_metadata.prompt_token_count
    response_tokens = response_metadata.candidates_token_count

    if args.verbose:
        print(f"User prompt: {args.prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {response_tokens}")

    if response.function_calls:
        function_results = []
        for call in response.function_calls:
            function_call_result = call_function(call, verbose=args.verbose)
            if (
                not function_call_result.parts
                or not function_call_result.parts[0].function_response
                or not function_call_result.parts[0].function_response.response
            ):
                raise RuntimeError(f"Empty function response for {call.name}")
            
            function_results.append(function_call_result.parts[0])
            if args.verbose:
                print(f"-> Result: {function_call_result.parts[0].function_response.response['result']}")
        messages.append(types.Content(role="user", parts=function_results))
    else:
        print(f"Response: {response.text}")
        completed = True
        break

if not completed:
    print("Maximum number of iterations reached with no final response.")
    sys.exit(1)