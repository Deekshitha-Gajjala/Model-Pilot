import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SummaryResult:
    summary: str
    source_characters: int


def summarize(text: str, sentence_limit: int = 1) -> SummaryResult:
    cleaned = re.sub(r"\s+", " ", text.strip())
    cleaned = re.sub(
        r"^(?:summarize|summary|brief)\s*:?\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )
    if not cleaned:
        return SummaryResult(summary="", source_characters=0)

    sentences = [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", cleaned)
        if sentence.strip()
    ]
    limit = max(1, min(sentence_limit, 5))
    summary = " ".join(sentences[:limit])
    return SummaryResult(summary=summary, source_characters=len(cleaned))
