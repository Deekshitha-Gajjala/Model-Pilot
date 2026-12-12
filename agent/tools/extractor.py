import re
from dataclasses import dataclass


@dataclass(frozen=True)
class ExtractionResult:
    data: dict[str, str]


def extract_structured_information(text: str) -> ExtractionResult:
    data: dict[str, str] = {}
    source = re.sub(
        r"^\s*(?:please\s+)?(?:extract|parse)\s*:?\s+",
        "",
        text,
        flags=re.IGNORECASE,
    )

    for match in re.finditer(
        r"\b([A-Za-z][A-Za-z0-9 _-]{1,30})\s*[:=]\s*([^,\n;]+)",
        source,
    ):
        key = re.sub(r"\s+", "_", match.group(1).strip().lower())
        data[key] = match.group(2).strip()

    email = re.search(r"\b\S+@\S+\.\S+\b", source)
    if email:
        data["email"] = email.group(0)

    return ExtractionResult(data=data)
