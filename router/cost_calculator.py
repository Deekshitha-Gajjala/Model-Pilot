from router.model_registry import ModelConfig


def estimate_cost(
    input_tokens: int,
    output_tokens: int,
    model: ModelConfig,
) -> float:
    input_cost = (max(input_tokens, 0) / 1_000_000) * model.input_usd_per_million
    output_cost = (max(output_tokens, 0) / 1_000_000) * model.output_usd_per_million
    return round(input_cost + output_cost, 10)
