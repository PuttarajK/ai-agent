# Tool functions the model can ask my code to run
import ast
import operator
import json
import urllib.parse
import urllib.request
import config

import memory

from datetime import datetime
from pathlib import Path
from ddgs import DDGS

# Files are only allowed inside this folder
WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {".txt", ".md", ".json", ".csv"}

_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

def _eval_node(node):
    """Evaluate a parsed math expression using only allowed operators."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("exponent too large")
        return _OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
        return _OPERATORS [type(node.op)](_eval_node(node.operand))
    raise ValueError("unsupported expression")

def _safe_path(filename: str) -> Path:
    """Return a path inside the workspace, or raise an error if it escapes."""
    path = (WORKSPACE / filename).resolve()
    if WORKSPACE.resolve() not in path.parents:
        raise ValueError("access outside the workspace folder is not allowed")
    return path

def get_time() -> str:
    """Returns the current local date and time as text."""
    return datetime.now().strftime("%Y-%m-%D %H:%M:%S")

def calculator(expression: str) -> str:
    """Calculates a math expression such as '12 * ( 3 + 4 )'. Supports + - * / and **."""
    try:
        tree = ast.parse(expression, mode="eval")
        return str(_eval_node(tree.body))
    except ZeroDivisionError:
        return "Error: division by zero"
    except Exception as error:
        return f"Error: {error}"

def read_file(filename: str) -> str:
    """Reads a text file from the workspace folder and returns its content."""
    try:
        path = _safe_path(filename)
        if not path.is_file():
            return f"Error: file '{filename}' does not exist"
        return path.read_text (encoding="utf-8")[:5000]
    except Exception as error:
        return f"Error: {error}"

def write_file(filename: str, content: str) -> str:
    """Writes text to a .txt, .md, .json or .csv file in the workspace folder, replacing old content."""
    try:
        path = _safe_path(filename)
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            return "Error: only .txt, .md, .json and .csv files are allowed"
        if len(content) > config.MAX_FILE_CHARS:
            return f"Error: content too long (limit {config.MAX_FILE_CHARS} characters)"
        path.write_text(content, encoding="utf-8")
        return f"Saved {len(content)} characters to {filename}"
    except Exception as error:
        return f"Error: {error}"


def web_search(query: str, max_results: int = 5) -> str:
    """Searches the web ande returns with title, link and summary. Use for currect facts or news."""
    try:
        max_results = min(max_results, 5)
        results = DDGS().text(query, max_results=max_results)
    except Exception as error:
        return f"Error: web search failed: {error}"

    if not results:
        return "No results found."

    lines = []
    for item in results:
        lines.append(f"{item['title']}\n{item['href']}\n{item['body']}")
    return "\n\n".join(lines)

def _get_json(url):
    """Download a web address and read the JSON reply."""
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))

def get_weather(city: str) -> str:
    """Gets the current weather for a city name such as 'MUMBAI' or 'London'."""
    try:
        geo = _get_json(
            "https://geocoding-api.open-meteo.com/v1/search?name="
            + urllib.parse.quote(city)
            + "&count=1"
        )
        if not geo.get("results"):
            return f"Error: city '{city}' was not found"
        place = geo["results"][0]
        weather = _get_json(
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={place['latitude']}&longitude={place['longitude']}"
            "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        )
        now = weather["current"]
        return (
            f"{place['name']}, {place.get('country', '')}: "
            f"{now['temperature_2m']} C, humidity {now['relative_humidity_2m']}%, "
            f"wind {now['wind_speed_10m']} km/h"
        )
    except Exception as error:
        return f"Error: could not get the weather: {error}"

def add_note(text: str) -> str:
    """Saves a short note for the user, such as a reminder or an idea."""
    text = text.strip()
    if not text or len(text) > 500:
        return "Error: a note must be 1 to 500 characters"
    memory.add_note(text)
    return "Note saved."

def list_notes() -> str:
    """Lists the user's saved notes, newest first."""
    notes = memory.list_notes()
    if not notes:
        return "You have no notes yet."
    return "\n".join(f"{n['id']}. {n['text']} ({n['created_at']})" for n in notes)

def remember_fact(fact: str) -> str:
    """SAves one short lasting fact the user stated about themselves, such as their name, goals or preferences, for future chats."""
    fact = fact.strip()
    if not fact or len(fact) > 200:
        return "Error: a fact must be 1 to 200 characters"
    memory.add_fact(fact)
    return "Saved."

# Every tool the model may use
ALL_TOOLS = [
    get_time, calculator, read_file, write_file, web_search,
    get_weather, add_note, list_notes, remember_fact,
    ]

SAFE_TOOLS = [get_time, calculator, web_search, get_weather]

TOOL_LIST = SAFE_TOOLS if config.DEMO_MODE else ALL_TOOLS
# Name -> function, so my code can find a tool the model asks for
TOOL_REGISTRY = {func.__name__: func for func in TOOL_LIST}