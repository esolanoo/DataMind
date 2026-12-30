"""
Baseline Text-to-SQL evaluation runner.

Run from the repository root:
    python -m evaluation.test_text_to_sql
    python -m evaluation.test_text_to_sql --limit 5
    python -m evaluation.test_text_to_sql --ids DM003 DM018
    python -m evaluation.test_text_to_sql --pause 2

This script calls the LLM and validates generated SQL through TextToSQLEngine.
It does NOT execute generated SQL against Azure SQL.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from backend.ai.text_to_sql import TextToSQLEngine, SQLGenerationError


BASE_DIR = Path(__file__).resolve().parent
QUESTIONS_FILE = BASE_DIR / "questions.json"
DEFAULT_OUTPUT = BASE_DIR / "results_latest.json"


def load_cases() -> list[dict[str, Any]]:
    with QUESTIONS_FILE.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    cases = payload.get("cases")
    if not isinstance(cases, list):
        raise ValueError("questions.json must contain a 'cases' list.")

    return cases


def run_case(engine: TextToSQLEngine, case: dict[str, Any]) -> dict[str, Any]:

    result = {
        "id": case["id"],
        "category": case["category"],
        "language": case["language"],
        "question": case["question"],
        "status": "failed",
        "sql": None,
        "model": None,
        "prompt_tokens": None,
        "completion_tokens": None,
        "total_tokens": None,
        "finish_reason": None,
        "response_id": None,
        "duration_seconds": None,
        "raw_response": None,
        "error": None,
    }

    try:
        generated = engine.generate_sql(case["question"])

        result.update({
          "status": generated.status,
          "sql": generated.sql,
          "model": generated.model,
          "prompt_tokens": generated.prompt_tokens,
          "completion_tokens": generated.completion_tokens,
          "total_tokens": generated.total_tokens,
          "finish_reason": generated.finish_reason,
          "response_id": generated.response_id,
          "duration_seconds": generated.duration_seconds,
          "raw_response": generated.raw_response,
          "error": generated.error
        })
    
    except SQLGenerationError as error:
      
        generated = error.result

        result.update({
          "status": generated.status,
          "sql": generated.sql,
          "model": generated.model,
          "prompt_tokens": generated.prompt_tokens,
          "completion_tokens": generated.completion_tokens,
          "total_tokens": generated.total_tokens,
          "finish_reason": generated.finish_reason,
          "response_id": generated.response_id,
          "duration_seconds": generated.duration_seconds,
          "raw_response": generated.raw_response,
          "error": str(error)
        })
      

    except Exception as error:
      
        result.update({
          "status": "failed",
          "sql": None,
          "model": engine.llm.model,
          "prompt_tokens": None,
          "completion_tokens": None,
          "total_tokens": None,
          "finish_reason": None,
          "response_id": None,
          "duration_seconds": None,
          "raw_response": None,
          "error": str(error)
        })
        
    return result


def summarize(results: list[dict[str, Any]]) -> dict[str, Any]:
    successful = [item for item in results if item["status"] == "success"]
    failed = [item for item in results if item["status"] != "success"]

    def token_sum(field: str) -> int:
        return sum(item[field] or 0 for item in successful)

    return {
        "total_cases": len(results),
        "successful": len(successful),
        "failed": len(failed),
        "success_rate": round(len(successful) / len(results), 4) if results else 0,
        "prompt_tokens": token_sum("prompt_tokens"),
        "completion_tokens": token_sum("completion_tokens"),
        "total_tokens": token_sum("total_tokens"),
        "average_prompt_tokens": round(
            token_sum("prompt_tokens") / len(successful), 2
        ) if successful else 0,
        "average_completion_tokens": round(
            token_sum("completion_tokens") / len(successful), 2
        ) if successful else 0,
        "average_total_tokens": round(
            token_sum("total_tokens") / len(successful), 2
        ) if successful else 0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run DataMind's baseline Text-to-SQL evaluation."
    )
    parser.add_argument("--limit", type=int, default=None,
                        help="Run only the first N cases.")
    parser.add_argument("--ids", nargs="*",
                        help="Run only selected case IDs, e.g. DM003 DM018.")
    parser.add_argument("--pause", type=float, default=1.0,
                        help="Seconds to wait between requests. Default: 1.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Path for the JSON results file.")
    args = parser.parse_args()

    cases = load_cases()

    if args.ids:
        requested = set(args.ids)
        cases = [case for case in cases if case["id"] in requested]
        missing = requested - {case["id"] for case in cases}
        if missing:
            raise ValueError(f"Unknown case IDs: {', '.join(sorted(missing))}")

    if args.limit is not None:
        if args.limit < 1:
            raise ValueError("--limit must be greater than zero.")
        cases = cases[:args.limit]

    if not cases:
        raise ValueError("No evaluation cases selected.")

    engine = TextToSQLEngine()
    results: list[dict[str, Any]] = []

    print(f"Running {len(cases)} cases with model: {engine.llm.model}")

    for index, case in enumerate(cases, start=1):
        print(f"[{index}/{len(cases)}] {case['id']} - {case['category']}")
        result = run_case(engine, case)
        results.append(result)

        if result["status"] == "success":
            print(
                f"  SUCCESS | tokens: {result['total_tokens']} "
                f"| time: {result['duration_seconds']}s"
            )
        else:
            print(f"  FAILED  | {result['error']}")

        if index < len(cases) and args.pause > 0:
            time.sleep(args.pause)

    summary = summarize(results)
    output_payload = {
        "run_at_utc": datetime.now(timezone.utc).isoformat(),
        "model": engine.llm.model,
        "summary": summary,
        "results": results,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(output_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print("\nEvaluation summary")
    print(json.dumps(summary, indent=2))
    print(f"\nDetailed results saved to: {args.output}")


if __name__ == "__main__":
    main()
