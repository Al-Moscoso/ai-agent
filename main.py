import os
import sys
from dotenv import load_dotenv
from openai import OpenAI
import argparse
from prompts import system_prompt
from call_function import available_functions
import json
from call_function import call_function
from config import WORKING_DIRECTORY, MODEL, MAX_ITERATIONS






def main():
    parser = argparse.ArgumentParser(description="A small AI coding agent that can read, write, and run files in one folder")
    parser.add_argument("user_prompt", type=str, help="What you want the agent to do")
    parser.add_argument("--verbose", action="store_true", help="Show tool calls, results, and token usage")
    parser.add_argument("--workdir", default=WORKING_DIRECTORY, help=f"Folder the agent may work in (default: {WORKING_DIRECTORY})")
    parser.add_argument("--model", default=MODEL, help=f"OpenRouter model to use (default: {MODEL})")
    parser.add_argument("--max-iterations", type=int, default=MAX_ITERATIONS, help=f"Maximum agent loop iterations (default: {MAX_ITERATIONS})")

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
            raise RuntimeError("OPENROUTER_API_KEY is not set. Copy .env.example to .env and add your key.")


    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,

    )


    for _ in range(args.max_iterations):
        try:
            response = client.chat.completions.create(
                model=args.model,
                messages=messages,
                tools=available_functions,
                temperature=0, # temperature=0 means no creativity, temperature=1 means maximum creativity, this helps resolve the problem when asking the agent to run the functions

            )

            if not response.usage:
                raise RuntimeError("API response appears to be malformed")

            # Here


            if args.verbose:
                print("Prompt tokens:", response.usage.prompt_tokens)
                print("Response tokens:", response.usage.completion_tokens)
                # print(f"-> {result_message['content']}")

            message = response.choices[0].message
            messages.append(message)


            if not message.tool_calls:
                print("Response:")
                print(message.content)
                return

            for tool_call in message.tool_calls:
                if tool_call.type != "function":
                    continue

                result_message = call_function(tool_call, working_directory=args.workdir, verbose=args.verbose)

                

                if not result_message['content']:
                    raise Exception("No content in result message")

                if args.verbose:
                    print(f"-> {result_message['content']}")

                messages.append(result_message)

        except Exception as e:
            print(f"Error: {e}")
    
    print("reached maximum number of iterations")
    sys.exit(1)


if __name__ == "__main__":
    main()


