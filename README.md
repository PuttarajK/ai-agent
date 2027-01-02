# AI Agent

A Python AI agent built from scratch (no LangChain) using the Gemini API. It plans , uses tools, remembers past chats, and has a web interface.

![DEMO](docs/demo.gif.mp4)

## What it can do

- Plans multi-step tasks before acting 
- Uses tools: calculator, web search, weather, read/write files
- Chains several tools to finish one request
- Remembers chats after a restart (SQLite)
- Saves lasting facts about the user and summaries long chats
- Shows every tool call in the web interface
- Logs every plan, tool call, result and error 

## How it works

'''mermaid
flowchart TD
    U[User message] ---> P[Planner]
    P --> M[Model with tools]
    M -->|asks for a tool| T[Tool runner]
    T -->|result| M
    M -->|final answer| A[Answer to user]
    A --> DB[(SQLite memory)]
    DB --> M
'''

The model never runs anything itself. It asks for a tool, my code checks the request and runs it, and the result goes back to the model. The loop repeats until the model gives a final answer or the step limit is reached.

## Safety

- File tools only work inside the 'workspace' folder, with allowed extensions and a size limit
- The calculator never uses 'eval'
- Tool errors are sent back to the model as text
- A step limit and a tool-call limit stop endless loops
- Input length limits, and error messages that do not leak details
- API keys live in '.env', which is never commited

## Example prompts

- "What time is it and what is 99 * 99?"
- "What is 25% of 840, and save the answer to math.txt"
- "Write a file called todo.txt with 3 study tasks, then read it back to me"

## Project Structure

    app.py          Streamlit web interface
    main.py         terminal chat
    agent.py        planning and the agent loop
    tools.py        tool functions
    memory.py       SQLite: chats, notes, facts
    llm.py          Gemini client
    config.py       settings 
    logger.py       logging
    tests/          pytest tests

## Run it locally

    git clone https://github.com/PuttarajK/ai-agent.git
    cd ai-agent
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements-dev.txt

Create a '.env' file with 'API_KEY=your -gemini-api-key', then:

    streamlit run app.py        (web)
    python main.py              (terminal)
    python -m pytest            (tests)

    ## Example prompts

    - "What is the weather in Mumbai? Save a note with the temperature/"
    - "Web search for the latest Python version and save a short summary to python.txt." 
    - "What is 1234 * 5678?"

## Tech stack

Python, Gemini API (google.genai), SQLite, Streamlit, pytest, logging

## Limitations

- Free API limits can slow or stop responses
- Web search uses an unofficial package and can be rate-limited
- The planner adds one extra model call per request

## Future ideas

- Streaming answers
- More tools (email, calender)
- User accounts for the web app

