from google.genai import types

import memory

def test_sessions(temp_db):
    session_id = memory.create_session("First")
    assert memory.list_sessions()[0]["title"] == "First"
    memory.rename_session(session_id, "Renamed")
    assert memory.list_sessions()[0]["title"] == "Renamed"

def test_messages_round_trip(temp_db):
    session_id = memory.create_session("t")
    memory.save_message(
        session_id, types.Content(role="user", parts=[types.Part(text="hello")])
    )
    loaded = memory.load_messages(session_id)
    assert loaded[0].role == "user"
    assert loaded[0].parts[0].text == "hello"

def test_load_limit_returns_latest_in_order(temp_db):
    session_id = memory.create_session("t")
    for word in ["one", "two", "three"]:
        memory.save_message(
            session_id, types.Content(role="user", parts=[types.Part(text=word)])
        )
    loaded = memory.load_messages(session_id, limit=2)
    assert [m.parts[0].text for m in loaded] == ["two", "three"]

def test_facts_ignore_duplicates(temp_db):
    memory.add_fact("likes Python")
    memory.add_fact("likes Python")
    assert memory.list_facts() == ["likes Python"]

