import re
from dataclasses import dataclass

from agent.tools.calculator import calculate
from agent.tools.extractor import extract_structured_information
from agent.tools.summarizer import summarize


@dataclass
class AgentResult:
    task: str
    selected_tool: str
    tool_success: bool
    task_completed: bool
    final_answer: str
    error_category: str | None = None


def select_tool(task: str) -> str:
    normalized = task.lower()
    if re.search(r"\b(calculate|compute|what is|find)\b", normalized) or re.search(
        r"(?:\d+\s*[+\-*/%^]\s*\d+)", normalized
    ):
        return "calculator"
    if re.search(r"\b(extract|parse|key.?value|structured)\b", normalized):
        return "extractor"
    if re.search(r"\b(summarize|summary|brief)\b", normalized):
        return "summarizer"
    return "none"


def execute_agent_task(task: str) -> AgentResult:
    tool = select_tool(task)

    if tool == "calculator":
        try:
            result = calculate(task)
            answer = str(result.value)
            return AgentResult(
                task=task,
                selected_tool=tool,
                tool_success=True,
                task_completed=True,
                final_answer=answer,
            )
        except ValueError as exc:
            return AgentResult(
                task=task,
                selected_tool=tool,
                tool_success=False,
                task_completed=False,
                final_answer="",
                error_category=f"calculation_error:{str(exc)}",
            )

    if tool == "summarizer":
        result = summarize(task)
        return AgentResult(
            task=task,
            selected_tool=tool,
            tool_success=True,
            task_completed=True,
            final_answer=result.summary,
        )

    if tool == "extractor":
        result = extract_structured_information(task)
        if result.data:
            answer = ", ".join(f"{key}={value}" for key, value in result.data.items())
            return AgentResult(
                task=task,
                selected_tool=tool,
                tool_success=True,
                task_completed=True,
                final_answer=answer,
            )
        return AgentResult(
            task=task,
            selected_tool=tool,
            tool_success=False,
            task_completed=False,
            final_answer="",
            error_category="no_structured_data",
        )

    return AgentResult(
        task=task,
        selected_tool="none",
        tool_success=False,
        task_completed=False,
        final_answer="",
        error_category="unsupported_task",
    )
