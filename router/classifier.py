import re


COMPLEX_MARKERS = {
    "analyze",
    "architect",
    "compare",
    "debug",
    "design",
    "evaluate",
    "implement",
    "investigate",
    "multi-step",
    "plan",
    "reason",
    "refactor",
    "strategy",
    "trade-off",
    "troubleshoot",
}

MEDIUM_MARKERS = {
    "explain",
    "how",
    "list",
    "summarize",
    "steps",
    "why",
}


def classify_query_complexity(query: str) -> str:
    normalized = query.strip().lower()
    word_count = len(re.findall(r"\b[\w'-]+\b", normalized))

    if not normalized:
        return "SIMPLE"

    if word_count >= 45:
        return "COMPLEX"

    if any(marker in normalized for marker in COMPLEX_MARKERS):
        return "COMPLEX"

    if word_count >= 18 or any(marker in normalized for marker in MEDIUM_MARKERS):
        return "MEDIUM"

    return "SIMPLE"
