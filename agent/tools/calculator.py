import ast
import operator
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class CalculationResult:
    expression: str
    value: int | float


_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}


def _evaluate(node: ast.AST) -> int | float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        if abs(node.value) > 10**12:
            raise ValueError("Numeric value is too large")
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and (abs(right) > 100 or abs(left) > 10**6):
            raise ValueError("Exponentiation is not allowed for these values")
        return _OPERATORS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPERATORS:
        return _OPERATORS[type(node.op)](_evaluate(node.operand))
    raise ValueError("Expression contains an unsupported operation")


def extract_expression(task: str) -> str:
    match = re.search(
        r"(?:calculate|compute|what is|find)\s*:?\s*([0-9().+\-*/%^ \t]+)",
        task,
        flags=re.IGNORECASE,
    )
    if match:
        expression = match.group(1).strip().replace("^", "**")
        if expression:
            return expression

    candidates = re.findall(
        r"(?<![\w])(?:\d+(?:\.\d+)?)?(?:\s*[+\-*/%^]\s*\d+(?:\.\d+)?)+",
        task,
        flags=re.IGNORECASE,
    )
    if candidates:
        return candidates[-1].replace("^", "**").strip()
    raise ValueError("No arithmetic expression found")


def calculate(task: str) -> CalculationResult:
    expression = extract_expression(task)
    try:
        tree = ast.parse(expression, mode="eval")
        value = _evaluate(tree.body)
    except (SyntaxError, ValueError) as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError("Invalid arithmetic expression") from exc
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return CalculationResult(expression=expression, value=value)
