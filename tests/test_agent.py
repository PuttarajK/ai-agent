from google.genai import types

from agent import is_user_text, friendly_error, run_tool, trim_history

def user(text):
    return types.Content(role="user", parts=[types.Part(text=text)])

def model(text):
    return types.Content(role="model", parts=[types.Part(text=text)])

def tool_result():
    part = types.Part.from_function_response(name="x", response={"result": "1"})
    return types.Content(role="user", parts=[part])

def test_run_tool_works():
    assert run_tool("calculator", {"expression": "2 + 2"}) == "4"

def test_run_tool_unknown():
    assert "unknown tool" in run_tool("nope", {})

def test_run_tool_bad_arguments():
    assert run_tool("calculator", {"wrong": 1}).startswith("Error")

def test_tool_result_is_not_user_text():
    assert is_user_text(user("hi"))
    assert not is_user_text(tool_result())

def test_trim_starts_with_user_message():
    history = [user("a"), model("b"), user("c"), model("d")]
    trimmed = trim_history(history, 3)
    assert is_user_text(trimmed[0])

def test_trim_skips_tool_result_st_start():
    history = [tool_result(), model("x"), user("hi")]
    trimmed = trim_history(history, 3)
    assert trimmed[0].parts[0].text == "hi"

def test_friendly_error_hides_details():
    message = friendly_error(Exception("429 RESOURCE_EXHAUSTED secret details"))
    assert "secret" not in message
    assert "limit" in message