import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from google.genai.types import FunctionResponse
from prompts import system_prompt
from call_function import available_functions,call_function
import time



parser = argparse.ArgumentParser(description="ChatBot")
parser.add_argument("user_prompt",type=str,help="User Input for chatbot")
parser.add_argument('--verbose',action='store_true')
args = parser.parse_args()


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("No API key found")
model_name="gemini-3-flash-preview"
client = genai.Client(api_key=api_key)
messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

# model_response = client.models.generate_content(model=model_name,contents=messages)

def call_model():
    model_response = client.models.generate_content(
        model=model_name,
        contents=messages,
        config=types.GenerateContentConfig(tools=[available_functions],system_instruction=system_prompt,thinking_config=types.ThinkingConfig(
        include_thoughts=True,
        ))
    )
    if model_response.usage_metadata is None:
        raise RuntimeError("Uasage Data Missing")
    usage_metadata=model_response.usage_metadata
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print("Prompt tokens: ",str(usage_metadata.prompt_token_count))
        print("Response tokens: ",str(usage_metadata.candidates_token_count))
    if model_response.candidates:
        for candidate in model_response.candidates:
            messages.append(candidate.content)
    # if model_response.thought_signature:
    #     messages.append(model_response.thought_signature)
    if model_response.function_calls is not None:
        for function in model_response.function_calls:
            function_call_result = call_function(function,args.verbose)
            if function_call_result.parts is None or len(function_call_result.parts) == 0:
                raise Exception("No Return parts from funciton call")
            if not isinstance(function_call_result.parts[0].function_response,FunctionResponse):
                raise Exception("No Return parts from funciton call")
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("No Return parts from funciton call")
            messages.append(function_call_result)
            # print(f"Calling function: {function.name}({function.args})")
        return False
            
    if model_response.function_calls is None:
        print(model_response.text)
        return True

def main():
    for _ in range(20):
        if call_model():
            exit(0)
        time.sleep(5)
    print("Coding did not complete the task")
    exit(1)


if __name__ == "__main__":
    main()
