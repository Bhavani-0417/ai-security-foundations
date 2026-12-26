import csv
import json
from pathlib import Path
REQUIRED_COLUMNS = {"school", "studytime", "G1", "G2", "G3"}
def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    csv_path = repo_root / "data" / "student-mat.csv"
    out_path = repo_root / "data" / "students.json"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing CSV at {csv_path}")
    records = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing expected columns: {sorted(missing)}")
        for idx, row in enumerate(reader, start=1):
            records.append(
                {
                    "student_id": f"S{idx:03d}",
                    "school": row["school"],
                    "studytime": int(row["studytime"]),
                    "g1": int(row["G1"]),
                    "g2": int(row["G2"]),
                    "g3": int(row["G3"]),
                }
            )
    out_path.write_text(
        json.dumps(records, separators=(",", ":")),
        encoding="utf-8",
    )
    size_kb = out_path.stat().st_size / 1024
    print(f"Wrote {len(records)} records to {out_path} ({size_kb:.1f} KB)")
if __name__ == "__main__":
    main()