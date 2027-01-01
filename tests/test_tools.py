import tools

def test_calculator_basic():
    assert tools.calculator("12 * (3 + 4)") == "84"

def test_calculator_divide_by_zero():
    assert "division by zero" in tools.calculator("10 / 0")

def test_calculator_rejects_code():
    assert tools.calculator("__import__('os')").startswith("Error")

def test_calculator_rejects_huge_power():
    assert tools.calculator("10 ** 999").startswith("Error")

def test_write_then_read_file(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE", tmp_path)
    assert "Saved" in tools.write_file("hi.txt", "hello")
    assert tools.read_file("hi.txt") == "hello"

def test_read_missing_file(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE", tmp_path)
    assert tools.read_file("nope.txt").startswith("Error")

def test_file_tools_block_escape(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE", tmp_path)
    assert tools.read_file("../secret.txt").startswith("Error")
    assert tools.write_file("../evil.txt", "x").startswith("Error")

def test_notes(temp_db):
    assert tools.list_notes() == "You have no notes yet."
    tools.add_note("buy milk")
    assert "buy milk" in tools.list_notes()

def test_note_too_long(temp_db):
    assert tools.add_note("x" * 501).startswith("Error")

def test_web_search_formats_results(monkeypatch):
    class FakeSearch:
        def text(self, query, max_results=5):
            return [{"title": "T", "href": "http://x", "body": "B"}]

    monkeypatch.setattr(tools, "DDGS", FakeSearch)
    assert "http://x" in tools.web_search("python")

def test_web_search_error_is_text(monkeypatch):
    class BrokenSearch:
        def text(self, query, max_results=5):
            raise RuntimeError("boom")
    
    monkeypatch.setattr(tools, "DDGS", BrokenSearch)
    assert tools.web_search("python").startswith("Error")

def test_weather_formats_result(monkeypatch):
    def fake_json(url):
        if "geocoding" in url:
            return {"results": [{"name": "Pune", "country": "India", "latitude": 18.5, "longitude": 73.8}]}
        return {"current": {"temperature_2m": 28.0, "relative_humidity_2m": 50, "wind_speed_10m": 5.0}}

    monkeypatch.setattr(tools, "_get_json", fake_json)
    result = tools.get_weather("Pune")
    assert "Pune" in result and "28.0" in result

def test_write_rejects_bad_extensions(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE", tmp_path)
    assert tools.write_file("run.py", "print(1)").startswith("Error")

def test_write_rejects_huge_content(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "WORKSPACE", tmp_path)
    assert tools.write_file("big.txt", "x" * 30000).startswith("Error")