from fastapi.testclient import TestClient

from agent.agent_executor import execute_agent_task, select_tool
from agent.tools.calculator import calculate
from agent.tools.extractor import extract_structured_information
from agent.tools.summarizer import summarize
from backend.main import app


def test_calculator_supports_safe_arithmetic():
    result = calculate("Calculate 12 * (3 + 4)")
    assert result.value == 84


def test_calculator_rejects_non_arithmetic_code():
    try:
        calculate("Calculate __import__('os').getcwd()")
    except ValueError:
        assert True
    else:
        assert False


def test_summarizer_returns_leading_sentences():
    result = summarize("First sentence. Second sentence. Third sentence.")
    assert result.summary == "First sentence."


def test_summarizer_respects_sentence_limit():
    result = summarize(
        "First sentence. Second sentence. Third sentence.",
        sentence_limit=2,
    )
    assert result.summary == "First sentence. Second sentence."


def test_structured_extractor_returns_key_values():
    result = extract_structured_information(
        "Extract Name: Ada; Email: ada@example.com; Role=Engineer"
    )
    assert result.data["name"] == "Ada"
    assert result.data["email"] == "ada@example.com"
    assert result.data["role"] == "Engineer"


def test_agent_tool_selection():
    assert select_tool("Calculate 25 * 4") == "calculator"
    assert select_tool("Summarize this text") == "summarizer"
    assert select_tool("Extract name: Ada") == "extractor"


def test_agent_execute_api_and_history():
    with TestClient(app) as client:
        response = client.post(
            "/api/agent/execute",
            json={"task": "Calculate 7 * 8"},
        )
        history = client.get("/api/agent/history")

    assert response.status_code == 200
    body = response.json()
    assert body["selected_tool"] == "calculator"
    assert body["final_answer"] == "56"
    assert body["task_completed"] is True
    assert history.status_code == 200
