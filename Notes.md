Building an AI Agent in Pyhton
I am a BCA final-year Student. I am building an AI Agent from scratch to learn how these things really work. 

What I did each day
Day 1: Setup
- I installed Git and VS Code along with Python.
- I made a virtual environment (venv). It keeps the project's packages seperate from the rest of my laptop.
- I made a .gitignore file. It tells Git which files not to upload.
- I pushed my first commit to GitHub.

Day 2: API Key
- An API key is like a password for AI Service.
- I saved it in a .env file and added .env to .gitignore, so it never goes to GitHub.
- I installed packages with pip.

Day 3: First model call
- My code sent a question to Gemini and printed the answer.
- A system prompt tells the model how to behave. One line can change the whole style of the reply.
- I used try/except so an error shows a clear message and does not crash the program.

Day 4: Chat loop
- while True repeats code again and again and break stops it.
- inputs() waits for me to type something.
- I added quit and exit to stop the chat.

Day 5: Memory 
- My chatboot forgot my name after one message. The model does not remember anything between calls.
- The fix: my problem keeps all messages in a list and sends the whole list every time.
- I keep only the last 20 messages so the list does not grow forever.

Day 6: Tool calling and cleaner code
- I split one big file into smaller files.
- I learned how tool calling works

## Docstring experiment (Day 10)
- With the good docstring, "What is 1234 * 5678" asked for: calculator
- With "Does stuff.", It asked for: calculator {'expression': '1234 * 5678'}
- What I learned: the model picks tools from the name, the function name, description and the parameters, so a   clear description is also a part of the tool.

How tool calling works
The AI model cannot run code. It can only write text. So tools work like this:
1.I write a normal Python function, like get_time().
2.I tell the model that this function exists and what it does.
3.I ask: "What time is it?"
4.The model cannot know the time, so it asks me: "Please call get_time."
5.My code runs the function and gets the real time.
6.I send the result back, and the model writes the final answer.

Test Cases
1.What is 25% of 840, and save the answer to math.txt. | Tool used: calculator | Yes, it Worked with no errors. |

2.Search for today's top technology news and save 3 headlines to news.txt | Tool used: web_search for Tech News, again web_search for TechCrunch and write_file to save the headlines into news.txt file. | Yes, it worked with no errors. |

3.Read news.txt and tell me the second headline. | Tool used: read_file to read read the news.txt file and came up with the result. | Yes, it worked with no errors |

4.Write a file called todo.txt with 3 study tasks, then read it back to me. | Tools used: write_file to create todo.txt file and mention study tasks into it, and read_file to read content in that file. | Yes, it worked with no errors. |

5.What time is it and what is 99 * 99? | Tools used: get_time to extract present date and time. | Problems: Something went wrong while running the agent. Details: [Errno 11001] getaddrinfo failed, and [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl.c:1082) | Fix: By providing the proper internet access to laptop. | Yes, then it worked. |

6.Tell me a joke. | No tool is used. | Joke: Why don't scientists trust atoms? |

Why I split my code into files
Everything was in main.py and it was getting messy.
config.py -> Settings: API key, model name, message limit
llm.py -> Talks to Gemini
tools.py -> Tool functions like get_time
main.py -> Runs the chat

What I saw when I ran tool_test.py
The model asked to call: get_time
The arguments were: {}

Mistakes I made and what I learned

GitHub rejected my push. My real email was in the commits. I fixed it with GitHub's noreply email.
"getaddrinfo failed". My laptop had no internet.
"404 model not found". Google had removed the old model. I changed one line to a new model name.

Questions I still have
What if a tool fails in the middle of a task.
How many messages can I send before I hit the free limit?


## Week 3: Memory, planning and logging (Days 15 to 21)

### What I built this week

- Day 15: SQLite database (agent.db) with tables for sessions, messages, notes and facts
- Day 16: Saved every message and continued old chats after a restart
- Day 17: A planning step: the agent writes a short plan before using tools
- Day 18: Loggingg to 'agent.log' with timestamps
- Day 19: Two new tool: weather and notes
- Day 20: Long-term facts and summaries o f long chats
- Day 21: Full restart test, cleanup and docs

### What I learned

** SQLite and SQL **
- SQlite stores data in one file and comes with Python, so no sserver is needed.
- A primary key gives every row a unique id. 'AUTOINCREMENT' fills it in automatically.
- 'SELECT', 'WHERE', "ORDER BY', 'LIMIT' and 'COUNT' read data. 'INSERT' adds a row and 'UPDATE' changes one.
- Always use '?' placeholders. Joining text into SQL allows SQL injection.
- 'commit()' saves changes to disk.

** Saving memory **
- Messages are saved as JSON text and e=rebuilt into objects when loaded.
- I save messages only after a turn works, so the database never holds half-finished turns.
- I take a checkpoint ('len(history)') before each turn. If it fails, I delete everything after the checkpoint.
-  History must start with a normal user message. Cutting it in the middle of a tool call makes the API reject the request.

** Planning **
- The agent asks the model for a short numbered plan, or 'NO PLAN' for simple questions like "Hello".
- The plan goes into the system instruction for that turn only, so the saved chat stays clean.
- Cost: one extra model call per request.
- A good plan can still fail if a tool fails. Planning and tool reliability are seperate problems.

** Logging **
- 'print' disappears when the terminal closes. A log file keeps timestamps and stays on disk.
- Levels: INFO is normal, WARNING is odd, ERROR is a failure.
- The log rotates, so it can't grow forever. I never log the API key.

** Three kinds of memory **
- History: the recent chat.
- Facts: lasting things about me, saved in the database and loaded into every new chat.
- Summaries: old messages replaced by a short recap, to keep chats short.
- Safety rule: the agent must never save text from a web page as a fact, because bad text could poison future chats.

### What my tests showed

TEST                                                |RESULT
Closed the program, reopened it, continued the chat |Worked: it remembered my name and earlier messages.
New chat, asked "What do you know about me?"        |Refused: it knew my name, that I am a BCA student, and my Python developer goal.
Asked the agent to read agent.log                   |Refused: the file is outside the workspace folder, so the sandbox works.
Get-Content agent.log -Tail 30                      |The log shows users, plans, tool calls, results and final answers

### Things I noticed

- The agent can't read its own log or my '.env' files. That is good for safety, and I read the log myself with 'Get-Content agent.log -Tail 30'.
- Free tools such as search and the free API tier can be slow or limited, so error handling really matters.

### Questions I still have

- How can the agent find old information more cleverly, for example with embeddings?
- What happens to the database if two people use the app at once?
- How do I stop the agent from saving wrong facts about me?

## Breaking a test on purpose
- I changed the exponent limit from 100 to 100000.
- test_calculator_rejects_huge_power failed and showed the exact assert that broke.
- I changed it back and all tests passed.
- Lesson: tests protect my safety rules when I change code later.

