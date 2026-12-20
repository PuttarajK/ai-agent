# AI Agent

A Python AI agent built from scratch (no LangChain) with a chat loop, conversation memory, and tool calling. Work in progress.

## Status

- Week 1 done: setup, Gemini API csll, chat loop, memory, code split into modules
- Week 2 done: tools and the agent loop
- Week 3 Next: Saving memory in a database, planning and logging.

## Features

- Chat in the terminal with conversation memory
- Five tools the agent can use on its own:
    - **get_time**: current date and time
    - **calculator**: exact math (+ - * / and powers)
    - **read_file**: read a text file from the workspace folder
    - **write_file**: save a text to a file in the workspace folder
    - **web_search**: search to finish one request

## How it works

1. The model reads the conversation and may ask for a tool, but it never runs anything itself.
2. My code checks the request, runs the tool, and sends the result back to the model.
3. This repeats until the model gives a final answer, or until a step limit is reached.

## Safety

- File tools only work inside the 'workspace' folder, so the agent cannot read files like '.env'
- The calculator never uses 'eval', so it cannot run code
- Tool errors are sent back to the model as text, so one failure does not crash the program
- A step limit stops endless loops
- The API key lives in '.env', which is never commited

## Example prompts

- "What time is it and what is 99 * 99?"
- "What is 25% of 840, and save the answer to math.txt"
- "Write a file called todo.txt with 3 study tasks, then read it back to me"

## Project Structure

    main.py         chat loop in the terminal
    agent.py        the agent loop: ask the model, run tools, repeat
    tools.py        the tools and the tool registry
    llm.py          connection to Gemini
    config.py       settings (API key, model, limits)
    tool_test.py    experiment: which tool does the model ask for?
    Notes.md        my learning notes

## Run it

    git clone https://github.com/PuttarajK/ai-agent.git
    cd ai-agent
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt

Create a file named '.env' in the project folder with one line:

    API_KEY=your-gemini-api-key

Then start the agent: 

    python main.py

Type 'quit' or 'exit' to stop.

## Limitations

- Frre API limits can slow or stop responses
- Web search uses an unofficial package and can be rate-limited
- Memory is lost when the program closes (a database comes in week 3)

