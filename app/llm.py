import json
import os
import re
import time
from typing import Callable, Optional, TypeVar

from dotenv import load_dotenv
from openai import OpenAI, APIError
from pydantic import BaseModel, ValidationError

import logger as log

load_dotenv()

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY not found in .env")

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)

# Models
MODEL_EXTRACTION = os.getenv("MODEL_EXTRACTION", "openrouter/free")  # CV / job parsing
MODEL_REASONING = os.getenv("MODEL_REASONING", "openrouter/free")    # matching, writing, validation

T = TypeVar("T", bound=BaseModel)


def _strip_code_fences(text: str) -> str:
    """Some models wrap JSON in ```json ... ``` even when asked not to."""
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    return match.group(1) if match else text.strip()


MAX_RETRIES = 3


def _parse_json(content: str, schema: type[BaseModel]) -> dict:
    """Parse the reply and unwrap common bad shapes like {"CVProfile": {...}}."""
    data = json.loads(_strip_code_fences(content))

    if not isinstance(data, dict):
        raise ValueError(f"expected a JSON object, got {type(data).__name__}")

    fields = set(schema.model_fields)
    if not fields & set(data) and len(data) == 1:
        inner = next(iter(data.values()))
        if isinstance(inner, dict) and fields & set(inner):
            log.warn(f"unwrapped JSON from key '{next(iter(data))}'")
            data = inner

    if not fields & set(data):
        raise ValueError(f"reply has none of the expected fields; keys={list(data)[:8]}")

    return data


def _is_empty(result: BaseModel) -> bool:
    """True if every field is None / empty, i.e. the model returned nothing useful."""
    return all(v in (None, "", [], {}) for v in result.model_dump().values())


def _call(prompt: str, model: str, label: str, **kwargs) -> str:
    """Call the model, log what happens, and return the text content."""

    log.llm(f"{label} → model={model} | prompt={len(prompt)} chars")
    t0 = time.time()

    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        **kwargs
    )

    choice = response.choices[0]
    content = choice.message.content or ""
    usage = response.usage
    tokens = f"{usage.prompt_tokens}→{usage.completion_tokens} tok" if usage else "? tok"

    # openrouter/free picks the actual model; show which one answered
    log.info(
        f"answered by {response.model} | {time.time() - t0:.1f}s | {tokens} "
        f"| finish={choice.finish_reason}"
    )

    if not content.strip():
        reasoning = getattr(choice.message, "reasoning", None)
        if reasoning:
            log.warn(f"content empty, model only returned reasoning: {log.preview(reasoning, 120)}")

    return content


def generate_text(prompt: str, model: str = MODEL_REASONING, label: str = "text") -> str:
    """Send a prompt and return the generated text."""
    return _call(prompt, model, label)


def generate_structured(
    prompt: str,
    schema: type[T],
    model: str = MODEL_REASONING,
    label: str | None = None,
    check: Optional[Callable[[T], Optional[str]]] = None
) -> T:
    """Generate and validate structured output, retrying on empty/invalid replies."""

    label = label or schema.__name__
    last_error: Exception | None = None

    # Many free models ignore response_format, so spell the schema out in the prompt too
    full_prompt = (
        f"{prompt}\n\n"
        "Respond with ONLY a single JSON object (no markdown, no commentary) "
        "whose top-level keys are the properties of this JSON schema:\n"
        f"{json.dumps(schema.model_json_schema(), ensure_ascii=False)}"
    )

    for attempt in range(1, MAX_RETRIES + 1):
        if attempt > 1:
            log.warn(f"retry {attempt}/{MAX_RETRIES} for {label}")

        content = ""
        try:
            content = _call(
                full_prompt, model, f"{label} (attempt {attempt})",
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": schema.__name__,
                        # Pydantic schemas with optional/default fields don't meet
                        # OpenAI strict-mode rules, so keep this non-strict and
                        # rely on Pydantic validation below.
                        "strict": False,
                        "schema": schema.model_json_schema()
                    }
                },
                # Only route to providers that support response_format
                extra_body={"provider": {"require_parameters": True}}
            )

            if not content.strip():
                raise ValueError("empty response")

            result = schema.model_validate(_parse_json(content, schema))

            if _is_empty(result):
                raise ValueError("parsed OK but every field is empty")

            if check and (problem := check(result)):
                raise ValueError(f"sanity check failed: {problem}")

            log.ok(f"{label} parsed OK")
            return result

        except (ValueError, ValidationError, APIError) as e:
            last_error = e
            log.warn(f"{label} failed: {log.preview(str(e), 150)}")
            if content:
                log.info(f"raw reply: {log.preview(content, 200)}")
            time.sleep(1.5 * attempt)

    raise RuntimeError(f"{label}: no valid response after {MAX_RETRIES} attempts") from last_error
