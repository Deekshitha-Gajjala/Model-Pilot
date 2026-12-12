from collections.abc import Iterable
from typing import Protocol


class ResultLike(Protocol):
    task_completion: bool
    tool_selection_correct: bool
    tool_execution_success: bool
    answer_correct: bool
    failure_handled: bool
    passed: bool


def percentage(value: int, total: int) -> float:
    return round((value / total) * 100, 2) if total else 0.0


def calculate_metrics(results: Iterable[ResultLike]) -> dict[str, float | int]:
    items = list(results)
    total = len(items)
    if not total:
        return {
            "total": 0,
            "passed": 0,
            "task_completion_rate": 0.0,
            "tool_selection_accuracy": 0.0,
            "tool_execution_success_rate": 0.0,
            "answer_correctness": 0.0,
            "failure_handling_rate": 0.0,
            "overall_score": 0.0,
        }

    passed = sum(item.passed for item in items)
    task_completion = sum(item.task_completion for item in items)
    tool_selection = sum(item.tool_selection_correct for item in items)
    tool_execution = sum(item.tool_execution_success for item in items)
    answer_correct = sum(item.answer_correct for item in items)
    failure_handled = sum(item.failure_handled for item in items)

    return {
        "total": total,
        "passed": passed,
        "task_completion_rate": percentage(task_completion, total),
        "tool_selection_accuracy": percentage(tool_selection, total),
        "tool_execution_success_rate": percentage(tool_execution, total),
        "answer_correctness": percentage(answer_correct, total),
        "failure_handling_rate": percentage(failure_handled, total),
        "overall_score": percentage(passed, total),
    }
