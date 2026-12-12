from dataclasses import dataclass
from time import perf_counter

import httpx

from backend.config import settings
from router.classifier import classify_query_complexity
from router.cost_calculator import estimate_cost
from router.model_registry import (
    ModelConfig,
    get_fallback_model,
    get_model_config,
)


@dataclass
class RouteResult:
    request_id: str
    response: str
    category: str
    selected_model: str
    provider: str
    explanation: str
    latency_ms: float
    input_tokens: int
    output_tokens: int
    estimated_cost: float
    success: bool
    fallback_used: bool = False
    error_category: str | None = None


def _estimate_tokens(text: str) -> int:
    return max(1, len(text.strip().split()))


def _mock_response(query: str) -> str:
    return (
        "[Mock model response] "
        f"I received your query and would answer it using the configured model: {query}"
    )


async def _call_groq(query: str, model: ModelConfig) -> tuple[str, int, int]:
    if not settings.groq_api_key:
        raise httpx.HTTPError("GROQ_API_KEY is not configured")

    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model.name,
        "messages": [
            {"role": "system", "content": "Answer clearly and accurately."},
            {"role": "user", "content": query},
        ],
        "temperature": 0.2,
    }

    async with httpx.AsyncClient(timeout=settings.groq_timeout_seconds) as client:
        response = await client.post(
            settings.groq_api_url,
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

    content = data["choices"][0]["message"]["content"]
    usage = data.get("usage", {})
    input_tokens = int(usage.get("prompt_tokens", _estimate_tokens(query)))
    output_tokens = int(usage.get("completion_tokens", _estimate_tokens(content)))
    return content, input_tokens, output_tokens


async def route_query(query: str, request_id: str) -> RouteResult:
    category = classify_query_complexity(query)
    selected = get_model_config(category)
    start = perf_counter()

    if settings.model_mock_mode or not settings.groq_api_key:
        response = _mock_response(query)
        input_tokens = _estimate_tokens(query)
        output_tokens = _estimate_tokens(response)
        latency_ms = (perf_counter() - start) * 1000
        return RouteResult(
            request_id=request_id,
            response=response,
            category=category,
            selected_model=selected.name,
            provider=selected.provider,
            explanation=(
                f"{category} routing: word count and transparent keyword rules selected "
                f"{selected.name}; mock mode is enabled."
            ),
            latency_ms=round(latency_ms, 3),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            estimated_cost=estimate_cost(input_tokens, output_tokens, selected),
            success=True,
        )

    try:
        content, input_tokens, output_tokens = await _call_groq(query, selected)
    except httpx.TimeoutException:
        fallback = get_fallback_model(category)
        try:
            content, input_tokens, output_tokens = await _call_groq(query, fallback)
            selected = fallback
            fallback_used = True
            error_category = None
        except Exception as exc:
            latency_ms = (perf_counter() - start) * 1000
            return RouteResult(
                request_id=request_id,
                response="",
                category=category,
                selected_model=selected.name,
                provider=selected.provider,
                explanation=f"{category} routing selected {selected.name}, then fallback failed.",
                latency_ms=round(latency_ms, 3),
                input_tokens=0,
                output_tokens=0,
                estimated_cost=0.0,
                success=False,
                fallback_used=True,
                error_category="timeout_or_provider_error",
            )
    except httpx.HTTPStatusError as exc:
        latency_ms = (perf_counter() - start) * 1000
        return RouteResult(
            request_id=request_id,
            response="",
            category=category,
            selected_model=selected.name,
            provider=selected.provider,
            explanation=f"{category} routing selected {selected.name}, but provider HTTP status was {exc.response.status_code}.",
            latency_ms=round(latency_ms, 3),
            input_tokens=0,
            output_tokens=0,
            estimated_cost=0.0,
            success=False,
            error_category="provider_http_error",
        )
    except Exception:
        latency_ms = (perf_counter() - start) * 1000
        return RouteResult(
            request_id=request_id,
            response="",
            category=category,
            selected_model=selected.name,
            provider=selected.provider,
            explanation=f"{category} routing selected {selected.name}, but provider execution failed.",
            latency_ms=round(latency_ms, 3),
            input_tokens=0,
            output_tokens=0,
            estimated_cost=0.0,
            success=False,
            error_category="provider_error",
        )
    else:
        fallback_used = False
        error_category = None

    latency_ms = (perf_counter() - start) * 1000
    return RouteResult(
        request_id=request_id,
        response=content,
        category=category,
        selected_model=selected.name,
        provider=selected.provider,
        explanation=(
            f"{category} routing selected {selected.name}."
            + (" A fallback model was used after timeout." if fallback_used else "")
        ),
        latency_ms=round(latency_ms, 3),
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        estimated_cost=estimate_cost(input_tokens, output_tokens, selected),
        success=True,
        fallback_used=fallback_used,
        error_category=error_category,
    )
