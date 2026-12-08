"""Evaluation harness for the SAC Agent selection tool.

Runs the curated dataset through select_protocol, scores top-1 accuracy against
the expected protocol, and, when GOOGLE_API_KEY is configured, asks an LLM judge
to rate recommendation quality on a 1-5 scale.

Usage:
    uv run python -m evals.run_evals
"""

import json
import re
import time
from pathlib import Path
from statistics import mean

from pydantic import BaseModel, Field, ValidationError

from src.config.settings import settings
from src.tools.select_protocol import select_protocol
from src.utils.opik_utils import trace_llm

EVALS_DIR = Path(__file__).resolve().parent


class JudgeVerdict(BaseModel):
    """Structured verdict returned by the LLM judge."""

    score: int = Field(ge=1, le=5, description="Recommendation quality, 1 (wrong protocol) to 5 (excellent fit)")
    verdict: str = Field(description="One-sentence justification")


JUDGE_PROMPT = """You are judging a protocol selection tool for agentic commerce.

Use case: {use_case}
Hard requirements: {requirements}
Tool recommendation: {name} ({abbreviation})
Stated reasons: {reasons}

Decide whether the recommendation is a sensible five-second decision for this use case,
given what the protocol actually does. Respond with JSON only:
{{"score": <integer 1-5>, "verdict": "<one sentence>"}}"""


def _parse_verdict(text: str) -> JudgeVerdict:
    cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    return JudgeVerdict.model_validate_json(cleaned)


@trace_llm
def judge_recommendation(use_case: str, requirements: str, recommendation: dict) -> JudgeVerdict | None:
    """Rate one recommendation. Returns None when the judge is unavailable or unreadable."""
    if not settings.google_api_key:
        return None
    from google import genai

    client = genai.Client(api_key=settings.google_api_key.get_secret_value())
    prompt = JUDGE_PROMPT.format(
        use_case=use_case,
        requirements=requirements or "none",
        name=recommendation["protocol"]["name"],
        abbreviation=recommendation["protocol"]["abbreviation"],
        reasons="; ".join(recommendation["reasons"]),
    )
    response = client.models.generate_content(model=settings.judge_model, contents=prompt)
    try:
        return _parse_verdict(response.text or "")
    except ValidationError as exc:
        # Self-fixing parse: send the exact error back once and retry.
        retry = client.models.generate_content(
            model=settings.judge_model,
            contents=f"{prompt}\n\nYour previous reply was not valid JSON for this schema: {exc.errors()[:2]}. "
            "Reply with valid JSON only.",
        )
        try:
            return _parse_verdict(retry.text or "")
        except ValidationError:
            return None


def run_evals() -> dict:
    """Run the dataset and return the aggregate report."""
    dataset = json.loads((EVALS_DIR / "dataset.json").read_text(encoding="utf-8"))
    samples = dataset["samples"]
    results = []
    judge_scores: list[int] = []
    judge_skipped = 0
    for sample in samples:
        recommendation = select_protocol(sample["use_case"], sample.get("requirements", ""))["recommendation"]
        hit = recommendation["protocol"]["id"] == sample["expected_protocol"]
        verdict = judge_recommendation(sample["use_case"], sample.get("requirements", ""), recommendation)
        if verdict is None:
            judge_skipped += 1
        else:
            judge_scores.append(verdict.score)
        results.append(
            {
                "id": sample["id"],
                "expected": sample["expected_protocol"],
                "predicted": recommendation["protocol"]["id"],
                "hit": hit,
                "score": recommendation["score"],
                "judge": verdict.model_dump() if verdict else None,
            }
        )
    return {
        "dataset": dataset["name"],
        "samples": len(samples),
        "top1_accuracy": sum(r["hit"] for r in results) / len(samples),
        "mean_judge_score": mean(judge_scores) if judge_scores else None,
        "judge_scored": len(judge_scores),
        "judge_skipped": judge_skipped,
        "results": results,
    }


def main() -> None:
    """Run the evaluation and print a summary."""
    started = time.perf_counter()
    report = run_evals()
    (EVALS_DIR / "last_run.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Dataset: {report['dataset']} ({report['samples']} samples)")
    print(f"Top-1 accuracy: {report['top1_accuracy']:.0%}")
    if report["mean_judge_score"] is not None:
        print(f"Mean judge score: {report['mean_judge_score']:.2f}/5 over {report['judge_scored']} judged samples")
    else:
        print("LLM judge: skipped (GOOGLE_API_KEY not set or judge unavailable)")
    misses = [r for r in report["results"] if not r["hit"]]
    if misses:
        print("Misses:")
        for miss in misses:
            print(f"  {miss['id']}: expected {miss['expected']}, got {miss['predicted']}")
    print(f"Finished in {time.perf_counter() - started:.1f}s; full report in evals/last_run.json")


if __name__ == "__main__":
    main()
