from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class ModelConfig:
    name: str
    provider: str
    category: str
    input_usd_per_million: float
    output_usd_per_million: float
    fallback: bool = False


MODEL_REGISTRY: Final[dict[str, ModelConfig]] = {
    "SIMPLE": ModelConfig(
        name="llama-3.1-8b-instant",
        provider="groq",
        category="SIMPLE",
        input_usd_per_million=0.05,
        output_usd_per_million=0.08,
    ),
    "MEDIUM": ModelConfig(
        name="llama-3.3-70b-versatile",
        provider="groq",
        category="MEDIUM",
        input_usd_per_million=0.59,
        output_usd_per_million=0.79,
        fallback=True,
    ),
    "COMPLEX": ModelConfig(
        name="llama-3.3-70b-versatile",
        provider="groq",
        category="COMPLEX",
        input_usd_per_million=0.59,
        output_usd_per_million=0.79,
    ),
}


def get_model_config(category: str) -> ModelConfig:
    return MODEL_REGISTRY[category]


def get_fallback_model(category: str) -> ModelConfig:
    return MODEL_REGISTRY["MEDIUM"] if category == "COMPLEX" else MODEL_REGISTRY["SIMPLE"]


def list_model_configs() -> list[dict]:
    return [
        {
            "category": category,
            "name": config.name,
            "provider": config.provider,
            "input_usd_per_million": config.input_usd_per_million,
            "output_usd_per_million": config.output_usd_per_million,
        }
        for category, config in MODEL_REGISTRY.items()
    ]
