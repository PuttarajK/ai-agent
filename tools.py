# Tool functions the model can ask my code to run
import ast
import operator
from datetime import datetime
from pathlib import Path
from ddgs import DDGS

# Files are only allowed inside this folder
WORKSPACE = Path(__file__).parent / "workspace"
WORKSPACE.mkdir(exist_ok=True)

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
            raise ValueError("expoent too large")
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
    """Writes text to a file in the workspace folder, replacing old content."""
    try:
        path = _safe_path(filename)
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

# Every tool the model may use
TOOL_LIST = [get_time, calculator, read_file, write_file, web_search]

# Name -> function, so my code can find a tool the model asks for
TOOL_REGISTRY = {func.__name__: func for func in TOOL_LIST}