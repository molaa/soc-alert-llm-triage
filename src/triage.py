import argparse
import json
import time
from pathlib import Path
from typing import Callable, Literal

from pydantic import BaseModel

PROMPT_PATH = Path(__file__).parent / "prompts" / "triage_v1.txt"


class TriageResult(BaseModel):
    alert_id: str
    estimated_criticity: Literal["low", "medium", "high", "critical"]
    likely_scenario: str
    key_observables: list[str]
    questions_for_l2: list[str]
    confidence: Literal["low", "medium", "high"]
    model_used: str
    elapsed_seconds: float


def load_prompt_template() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


def build_prompt(alert: dict) -> str:
    template = load_prompt_template()
    return template.replace("{alert_json}", json.dumps(alert, indent=2))


def call_ollama(prompt: str, model: str) -> str:
    import ollama

    response = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        format="json",
    )
    return response["message"]["content"]


def call_anthropic(prompt: str, model: str) -> str:
    import anthropic

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=model,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


def call_openai(prompt: str, model: str) -> str:
    from openai import OpenAI

    client = OpenAI()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content


BACKENDS: dict[str, Callable[[str, str], str]] = {
    "ollama": call_ollama,
    "anthropic": call_anthropic,
    "openai": call_openai,
}


def triage(alert: dict, backend: str, model: str) -> TriageResult:
    prompt = build_prompt(alert)
    start = time.perf_counter()
    raw = BACKENDS[backend](prompt, model)
    elapsed = time.perf_counter() - start
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Backend '{backend}' returned non-JSON content. "
            f"Parser error: {exc}. Raw response: {raw!r}"
        ) from exc
    parsed["model_used"] = model
    parsed["elapsed_seconds"] = round(elapsed, 3)
    return TriageResult(**parsed)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Triage a SOC alert via an LLM backend."
    )
    parser.add_argument(
        "--alert", type=Path, required=True, help="Path to the alert JSON file."
    )
    parser.add_argument(
        "--backend", choices=list(BACKENDS), default="ollama"
    )
    parser.add_argument(
        "--model", type=str, required=True, help="Backend-specific model name."
    )
    args = parser.parse_args()

    if not args.alert.is_file():
        raise FileNotFoundError(f"Alert file not found: {args.alert}")

    alert = json.loads(args.alert.read_text(encoding="utf-8"))
    result = triage(alert, args.backend, args.model)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
