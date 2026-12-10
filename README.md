# AI Agent

A Python AI agent built from scratch (no LangChain) with a chat loop, conversation memory, and tool calling. Work in progress.

## Status

- Week 1 done: setup, Gemini API csll, chat loop, memory, code split into modules
- Week 2 next: tools and the agent loop

## Project Structure

    config.py       settings (API key, model, limits)
    llm.py          connection to Gemini
    tools.py        tool functions
    main.py         chat loop
    tool_test.py    experiment: see the model request a tool
    Notes.md        my learning notes

## How to run
    
    git clone https://github.com/PuttarajK/ai-agent.git
    cd ai-agent
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt

Create a file named '.env' in the project folder with this line:

    API_KEY=your-gemeini-api-key

Then start the chat:

    python main.py

## Notes

Never commit your '.env' file. It is listed in '.gitignore'.

