import os
from dotenv import load_dotenv
from openai import OpenAI
import argparse
from prompts import system_prompt
from call_function import available_functions
import json
from call_function import call_function






def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    messages = [
           {"role": "system", "content": system_prompt},
           {"role": "user", "content": args.user_prompt},

    ]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")
        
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
        temperature=0, # temperature=0 means no creativity, temperature=1 means maximum creativity, this helps resolve the problem when asking the agent to run the functions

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

    # Here


    if args.verbose:
        print("Prompt tokens:", response.usage.prompt_tokens)
        print("Response tokens:", response.usage.completion_tokens)
        # print(f"-> {result_message['content']}")

    message = response.choices[0].message

    # result_message = call_function(message.tool_calls[0], args.verbose)
    # if not result_message['content']:
    #     raise Exception("No content in result message")
    if not message.tool_calls:
        print("Response:")
        print(message.content)
        return

    for tool_call in message.tool_calls:
        if tool_call.type != "function":
            continue
        #function_args = json.loads(tool_call.function.arguments or "{}")
        result_message = call_function(tool_call, args.verbose)
        if not result_message['content']:
            raise Exception("No content in result message")
        #print(f"Calling function: {tool_call.function.name}({function_args})")
        if args.verbose:
             print(f"-> {result_message['content']}")
        print(f"Calling function: {result_message['content']}({function_args})")
        



if __name__ == "__main__":
    main()


