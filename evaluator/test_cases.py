from dataclasses import dataclass


@dataclass(frozen=True)
class EvaluationTestCaseData:
    name: str
    suite: str
    task: str
    expected_result: str
    expected_tool: str


CORE_TEST_CASES = [
    EvaluationTestCaseData(
        name="calculator-multiplication",
        suite="core",
        task="Calculate 12 * 4",
        expected_result="48",
        expected_tool="calculator",
    ),
    EvaluationTestCaseData(
        name="calculator-precedence",
        suite="core",
        task="Calculate 10 + 5 * 2",
        expected_result="20",
        expected_tool="calculator",
    ),
    EvaluationTestCaseData(
        name="calculator-division",
        suite="core",
        task="Compute 100 / 4",
        expected_result="25",
        expected_tool="calculator",
    ),
    EvaluationTestCaseData(
        name="summarizer-basic",
        suite="core",
        task="Summarize: First sentence. Second sentence.",
        expected_result="First sentence.",
        expected_tool="summarizer",
    ),
    EvaluationTestCaseData(
        name="extractor-basic",
        suite="core",
        task="Extract Name: Ada; Email: ada@example.com; Role=Engineer",
        expected_result="name=Ada, email=ada@example.com, role=Engineer",
        expected_tool="extractor",
    ),
    EvaluationTestCaseData(
        name="unsupported-failure",
        suite="core",
        task="Tell me an unsupported fact",
        expected_result="",
        expected_tool="none",
    ),
]
