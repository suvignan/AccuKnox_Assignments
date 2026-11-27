import statistics
from pathlib import Path

import requests
import matplotlib
matplotlib.use("Agg")              
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
URL = "http://127.0.0.1:5000/scores"   
CHART_FILE = HERE / "scores_chart.png"


def fetch_scores(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Could not get scores: {e}")
        print("Is mock_api.py running?")
        raise SystemExit(1)

    # never trust external data: check it is JSON, and that it is a list
    try:
        data = response.json()
    except ValueError:
        print("API did not return valid JSON.")
        raise SystemExit(1)

    if not isinstance(data, list):
        print(f"Expected a list of records, got {type(data).__name__}.")
        raise SystemExit(1)

    return data


def check_record(record):
    # return None if the record is good, or a reason string if it is bad
    if not isinstance(record, dict):
        return "record is not an object"

    name = record.get("name")
    if not isinstance(name, str) or name.strip() == "":
        return "missing or invalid name"

    if "score" not in record:
        return "missing score"

    score = record["score"]
    # bool must be checked first: True/False are a kind of int in Python
    if isinstance(score, bool):
        return f"score is true/false, not a number: {score}"
    if not isinstance(score, (int, float)):
        return f"score is not a number: {score!r}"
    if not 0 <= score <= 100:
        return f"score out of range: {score}"

    return None


def validate(records):
    valid = []
    rejected = []

    for record in records:
        reason = check_record(record)
        if reason is None:
            valid.append(record)
        else:
            rejected.append((record, reason))

    return valid, rejected


def plot_scores(valid, avg, path):
    # highest score first, so the ranking is easy to read
    ranked = sorted(valid, key=lambda r: r["score"], reverse=True)
    names = [r["name"].strip() for r in ranked]
    scores = [r["score"] for r in ranked]

    fig, ax = plt.subplots(figsize=(10, 5.5))

    bars = ax.bar(names, scores, color="#4C72B0")   # one series, so one colour
    # value in the middle of each bar, well away from the average line
    ax.bar_label(bars, label_type="center", color="white", fontweight="bold")

    # neutral grey: the average is a reference line, not a warning
    ax.axhline(avg, color="#333333", linestyle="--", linewidth=1.5)
    ax.text(len(names) - 0.5, avg + 1.5, f"Average {avg:.2f}",
            color="#333333", ha="right", va="bottom")

    ax.grid(axis="y", alpha=0.3)                    # light gridlines help read values
    ax.set_axisbelow(True)                          # keep gridlines behind the bars

    ax.set_ylim(0, 110)                             # start at 0 so bar lengths are honest
    ax.set_title("Student test scores")
    ax.set_ylabel("Score (out of 100)")
    ax.spines[["top", "right"]].set_visible(False)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")

    fig.tight_layout()                              # keep rotated names inside the image
    fig.savefig(path, dpi=170)                      # sharp enough for Word/PDF
    plt.close(fig)


def main():
    records = fetch_scores(URL)
    valid, rejected = validate(records)

    for record, reason in rejected:
        print(f"Rejected: {record}  ({reason})")

    print(f"Valid {len(valid)} | rejected {len(rejected)}")

    if not valid:
        print("No valid scores to analyse.")
        raise SystemExit(1)

    scores = [record["score"] for record in valid]
    avg = statistics.mean(scores)
    print(f"Average {avg:.2f} | min {min(scores)} | max {max(scores)}")

    plot_scores(valid, avg, CHART_FILE)
    print(f"Chart saved to {CHART_FILE.name}")


if __name__ == "__main__":
    main()
