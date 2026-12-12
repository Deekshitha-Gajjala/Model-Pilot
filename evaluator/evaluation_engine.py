from dataclasses import dataclass

from agent.agent_executor import execute_agent_task
from evaluator.metrics import calculate_metrics
from evaluator.test_cases import CORE_TEST_CASES, EvaluationTestCaseData


@dataclass
class EvaluationCaseResult:
    test_case_name: str
    suite_name: str
    task_completion: bool
    tool_selection_correct: bool
    tool_execution_success: bool
    answer_correct: bool
    failure_handled: bool
    actual_result: str
    passed: bool


def normalize_answer(answer: str) -> str:
    return " ".join(answer.strip().lower().split())


def evaluate_case(test_case: EvaluationTestCaseData) -> EvaluationCaseResult:
    agent_result = execute_agent_task(test_case.task)
    tool_selection_correct = agent_result.selected_tool == test_case.expected_tool
    answer_correct = normalize_answer(agent_result.final_answer) == normalize_answer(
        test_case.expected_result
    )
    failure_handled = (
        test_case.expected_tool == "none"
        and agent_result.selected_tool == "none"
        and agent_result.error_category == "unsupported_task"
    ) or test_case.expected_tool != "none"
    passed = (
        agent_result.task_completed == (test_case.expected_tool != "none")
        and tool_selection_correct
        and agent_result.tool_success == (test_case.expected_tool != "none")
        and answer_correct
        and failure_handled
    )

    return EvaluationCaseResult(
        test_case_name=test_case.name,
        suite_name=test_case.suite,
        task_completion=agent_result.task_completed,
        tool_selection_correct=tool_selection_correct,
        tool_execution_success=agent_result.tool_success,
        answer_correct=answer_correct,
        failure_handled=failure_handled,
        actual_result=agent_result.final_answer,
        passed=passed,
    )


def run_evaluation(suite: str = "core") -> tuple[list[EvaluationCaseResult], dict]:
    test_cases = [case for case in CORE_TEST_CASES if case.suite == suite]
    results = [evaluate_case(case) for case in test_cases]
    return results, calculate_metrics(results)
