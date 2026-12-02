"""Task 2: fetch student test scores from an API, compute the average, draw a bar chart.

Usage:
    python task2_scores_chart.py [URL]

URL must return JSON shaped like [{"name": "Asha", "score": 82}, ...].
There is no standard public "student scores" API, so with no URL the script
reads data/sample_scores.json (same shape, made-up data).
"""
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib

matplotlib.use("Agg")  # render to a file, no display needed
import matplotlib.pyplot as plt  # noqa: E402
import requests  # noqa: E402

SAMPLE_PATH = Path(__file__).parent / "data" / "sample_scores.json"
OUTPUT_PNG = "scores_chart.png"
REQUEST_TIMEOUT_SECONDS = 15
MAX_SCORE = 100

Record = Dict[str, Any]


def validate_scores(records: Any) -> List[Record]:
    """Fail fast with a clear message if the data isn't a non-empty list of name/score records."""
    if not isinstance(records, list) or not records:
        raise ValueError("Expected a non-empty JSON list of {name, score} records.")
    for index, record in enumerate(records):
        valid = (
            isinstance(record, dict)
            and isinstance(record.get("name"), str)
            and isinstance(record.get("score"), (int, float))
            and not isinstance(record.get("score"), bool)
        )
        if not valid:
            raise ValueError(f"Record {index} must look like {{'name': str, 'score': number}}.")
    return records


def load_scores(url: Optional[str] = None) -> List[Record]:
    if url:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        return validate_scores(response.json())
    return validate_scores(json.loads(SAMPLE_PATH.read_text()))


def average_score(records: List[Record]) -> float:
    return sum(r["score"] for r in records) / len(records)


def draw_chart(records: List[Record], output_path: str = OUTPUT_PNG) -> str:
    average = average_score(records)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar([r["name"] for r in records], [r["score"] for r in records], color="#4c78a8")
    ax.axhline(average, color="#e45756", linestyle="--", label=f"Average = {average:.1f}")
    ax.bar_label(bars, padding=2)
    ax.set(title="Student test scores", ylabel="Score", ylim=(0, MAX_SCORE))
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    return output_path


def main(argv: List[str]) -> int:
    try:
        records = load_scores(argv[1] if len(argv) > 1 else None)
    except (requests.RequestException, ValueError, json.JSONDecodeError) as error:
        print(f"Could not load scores: {error}", file=sys.stderr)
        return 1
    print(f"Students: {len(records)} | Average score: {average_score(records):.2f}")
    print(f"Saved {draw_chart(records)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
