import argparse
import json
import os
import sys

from dotenv import load_dotenv
from openai import (
    OpenAI,
    RateLimitError
)

from call_function import available_functions, call_function
from constants import MAX_LOOPS
from prompts import system_prompt


def main(prompt: str, verbose: bool) -> None:
    load_dotenv()
    try:
        api_key = os.environ.get("OPENROUTER_API_KEY")
    except Exception as e:
        print("Failed to load api key.", e)

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt,},
    ]

    for _ in range(MAX_LOOPS):
        try:
            response = client.chat.completions.create(
                model="openrouter/free",
                messages=messages,
                tools=available_functions,
            )
        except RateLimitError as e:
            print(e.body.get("message", str(e)))
            sys.exit(e.code)

        if response.usage is None:
            raise RuntimeError("No response recieved.")

        if verbose:
            print(f"User prompt: {prompt}")
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

        message = response.choices[0].message
        messages.append(message)

        if (not message.tool_calls or
            message.tool_calls is None
        ):
            print(response.choices[0].message.content)
            return
        else:
            for tool_call in message.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments or "{}")
                # print(f"Calling function: {function_name}({function_args})")
                result_message = call_function(tool_call, verbose)

                if not result_message["content"]:
                    raise RuntimeError(f"No content returned for {function_name}")

                if verbose:
                    print(f"-> {result_message['content']}")

                messages.append(result_message)
            # end for tool_call...
        # end if (not message.tool_calls ...
    # end agent loop
    print(f"Failed to complete task in {MAX_LOOPS} loops.")
    sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    main(args.user_prompt, args.verbose)
