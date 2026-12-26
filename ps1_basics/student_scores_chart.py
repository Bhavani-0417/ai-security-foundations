import json
import math
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # Must run before importing pyplot for headless terminals/CI
import matplotlib.pyplot as plt
import requests

DEFAULT_API_URL = "https://dummyjson.com/c/876a-7a53-43e7-b4da"
GRADE_FIELDS = ("g1", "g2", "g3")
MIN_SCORE = 0
MAX_SCORE = 20

def fetch_student_records(api_url: str, backup_path: Path) -> tuple[list, str]:
    if api_url.startswith(("http://", "https://")):
        try:
            response = requests.get(
                api_url,
                headers={"User-Agent": "ai-security-foundations"},
                timeout=10,
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, list):
                raise ValueError("API JSON root must be a list of student records")
            return payload, f"live API ({api_url})"
        except (requests.RequestException, ValueError) as exc:
            print(f"[WARN] Live API failed ({exc}); falling back to local backup.")

    if not backup_path.exists():
        raise FileNotFoundError(f"Backup JSON not found at {backup_path}")

    records = json.loads(backup_path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("Backup JSON root must be a list of student records")
    return records, f"local backup ({backup_path.name})"
def is_valid_score(value) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    if not math.isfinite(value):
        return False
    return MIN_SCORE <= value <= MAX_SCORE
def validate_scores(records: list) -> tuple[list[dict], list[str]]:
    valid = []
    rejected = []
    for idx, record in enumerate(records):
        if not isinstance(record, dict):
            rejected.append(f"row {idx}: not a JSON object")
            continue

        student_id = record.get("student_id")
        if not student_id or not isinstance(student_id, str):
            rejected.append(f"row {idx}: missing or invalid student_id")
            continue

        bad_fields = [
            f"{field}={record.get(field)!r}"
            for field in GRADE_FIELDS
            if not is_valid_score(record.get(field))
        ]
        if bad_fields:
            rejected.append(f"{student_id}: invalid {', '.join(bad_fields)}")
            continue

        valid.append(
            {
                "student_id": student_id,
                "g1": float(record["g1"]),
                "g2": float(record["g2"]),
                "g3": float(record["g3"]),
            }
        )

    return valid, rejected
def save_chart(averages: dict[str, float], overall_avg: float, sample_size: int, output_path: Path) -> None:
    labels = ["G1 (Period 1)", "G2 (Period 2)", "G3 (Final)"]
    values = [averages["g1"], averages["g2"], averages["g3"]]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(labels, values, width=0.55, color="#2b6cb0")
    ax.axhline(
        overall_avg,
        linestyle="--",
        linewidth=1.5,
        color="#333333",
        label=f"Overall Avg: {overall_avg:.2f}",
    )
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 0.35,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontweight="bold",
        )
    ax.set_ylim(0, MAX_SCORE)
    ax.set_ylabel(f"Average Grade ({MIN_SCORE}–{MAX_SCORE} scale)")
    ax.set_title(f"Student Math Grades by Period (n={sample_size})")
    ax.set_axisbelow(True)
    ax.grid(axis="y", linestyle=":", alpha=0.6)
    ax.legend(loc="upper right")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)

def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    backup_path = repo_root / "data" / "students.json"
    output_path = repo_root / "outputs" / "student_scores_chart.png"
    api_url = os.getenv("STUDENT_SCORES_API_URL", DEFAULT_API_URL).strip()

    raw_records, source = fetch_student_records(api_url, backup_path)
    valid_records, rejected = validate_scores(raw_records)

    print(f"Data source: {source}")
    print(f"Records received: {len(raw_records)} | Valid: {len(valid_records)} | Rejected: {len(rejected)}")
    for reason in rejected[:5]:
        print(f"  - Skipped {reason}")

    if not valid_records:
        raise ValueError("No valid student records left after validation.")

    averages = {
        field: sum(r[field] for r in valid_records) / len(valid_records)
        for field in GRADE_FIELDS
    }
    overall_avg = sum(averages.values()) / len(averages)

    print(
        f"Averages (0-20): G1={averages['g1']:.2f}, "
        f"G2={averages['g2']:.2f}, G3={averages['g3']:.2f} | "
        f"Overall={overall_avg:.2f}"
    )

    save_chart(averages, overall_avg, len(valid_records), output_path)
    print(f"Chart saved to: {output_path}")

if __name__ == "__main__":
    main()