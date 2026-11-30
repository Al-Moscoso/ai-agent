import os
from dotenv import load_dotenv
from openai import OpenAI
import argparse
from prompts import system_prompt
from functions.call_functions import available_functions
import json






def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    messages = [
           {"role": "system", "content": system_prompt},
           {"role": "user", "content": args.user_prompt},

    ]


    load_dotenv()

    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("Key is none")


    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,

    )

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,
    )

    # if args.verbose:
    #     print(f"User prompt: {args.user_prompt}")
    #     print(f"Prompt tokens: {response.usage.prompt_tokens}")
    #     print(f"Response tokens: {response.usage.completion_tokens}")
     
    # print("Response:")
    # print(response.choices[0].message.content)

    # message = response.choices[0].message
    # if message.tool_calls:
    #     for tool_call in message.tool_calls:
    #         function_args = json.loads(tool_call.function.arguments or "{}")
    #         print(f"Calling function: {tool_call.function.name}({function_args})")

    if not response.usage:
        raise RuntimeError("API response appears to be malformed")

    if args.verbose:
        print("Prompt tokens:", response.usage.prompt_tokens)
        print("Response tokens:", response.usage.completion_tokens)

    message = response.choices[0].message
    if not message.tool_calls:
        print("Response:")
        print(message.content)
        return

    for tool_call in message.tool_calls:
        if tool_call.type != "function":
            continue
        function_args = json.loads(tool_call.function.arguments or "{}")
        print(f"Calling function: {tool_call.function.name}({function_args})")



if __name__ == "__main__":
    main()


