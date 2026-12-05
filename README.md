# ai-agent

A small command-line AI coding agent written in Python. You give it a request in plain English, and it works out which files to look at, reads them, runs Python scripts, writes changes, and keeps going until it has an answer.

I built this as the project for Boot.dev's **Build an AI Agent in Python** course. It's not meant to compete with real coding assistants. The point was to understand how an agent actually works under the hood: the loop, the tool calls, and the guardrails that keep it from wandering off.

## What it does

The agent can use four tools:

| Tool | What it does |
|---|---|
| `get_files_info` | Lists the files and folders in a directory, with sizes |
| `get_file_content` | Reads a file (capped at 10,000 characters so big files don't flood the context) |
| `run_python_file` | Runs a Python file with optional arguments and returns the output |
| `write_file` | Creates or overwrites a file |

By default, the agent works inside the small `calculator` app included in the repo. You can ask it things like "how does the calculator render results?" or "fix the bug in the calculator", and watch it explore the code and test its own changes.

## How it works

1. Your prompt goes to the LLM along with a system prompt and the list of available tools.
2. The model either answers directly or asks to call one or more tools.
3. The agent runs those tools, adds the results to the conversation, and sends everything back to the model.
4. That repeats until the model gives a final answer, or until it hits the iteration limit (20 by default).

That's the whole idea of an agent loop: the model decides what to do next, and the code does it and reports back.

## Guardrails

Letting an LLM read, write, and run files is a little scary, so a few limits are built in:

- **Locked to one folder.** Every path is resolved against the working folder (`calculator` by default), and anything that tries to escape it (`../`, absolute paths like `/bin`) gets refused.
- **The model never picks the folder.** The working directory is set by the code on every tool call, not taken from the model's arguments.
- **Only Python files can run**, and each run times out after 30 seconds.
- **Limited loop.** The agent stops after a maximum number of iterations (20 by default), so it can't spin forever.
- **No secrets in the repo.** The API key lives in a `.env` file, which is git-ignored.

## Setup

You'll need Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/Al-Moscoso/ai-agent.git
cd ai-agent
uv sync
```

Then copy the example settings file and add your [OpenRouter](https://openrouter.ai/) API key to `.env`:

```bash
cp .env.example .env
```

By default the agent uses OpenRouter's free model (`openrouter/free`), so you can try it without paying for anything.

## Usage

```bash
uv run main.py "what files are in the calculator project?"
uv run main.py "run the calculator with 3 + 5" --verbose
```

Options:

| Flag | What it does |
|---|---|
| `--verbose` | Shows each tool call, its result, and token usage |
| `--workdir PATH` | Folder the agent is allowed to work in (default: `./calculator`) |
| `--model NAME` | OpenRouter model to use (default: `openrouter/free`) |
| `--max-iterations N` | Maximum loop iterations (default: 20) |

The defaults live in `config.py` if you want to change them permanently.

## Tests

Each tool has a small test script that exercises the normal cases and the "should be refused" cases:

```bash
uv run test_get_files_info.py
uv run test_get_file_content.py
uv run test_run_python_file.py
uv run test_write_file.py
```

Heads up: `test_write_file.py` really does overwrite `calculator/lorem.txt` and `calculator/pkg/morelorem.txt`, so run `git checkout -- calculator` afterward if you want them back.

## Project layout

```
main.py             # CLI entry point and the agent loop
call_function.py    # Maps the model's tool calls to Python functions
prompts.py          # System prompt
config.py           # Default settings (folder, model, iteration limit, file read limit)
.env.example        # Template for your .env file
functions/          # The four tools and their schemas
calculator/         # Sample app the agent works on
test_*.py           # Test scripts for each tool
```

## What I learned

- An agent is mostly a loop plus a good set of tools. The model does the planning, but the code has to stay in control.
- Tool descriptions and schemas matter a lot. Vague descriptions mean the model calls the wrong tool or leaves out arguments.
- Guardrails aren't optional. The path checks were the first thing I had to get right before letting it touch files.
- Setting `temperature=0` made the tool calling noticeably more reliable.

## What's next

A few things I'd like to add:

- Turn the test scripts into proper `pytest` tests with assertions
- Ask for confirmation before writing files or running code
- Try it on a few different models and compare how well they plan
- Point it at some of my own integration-style scripts (CSV/JSON processing) instead of the calculator
