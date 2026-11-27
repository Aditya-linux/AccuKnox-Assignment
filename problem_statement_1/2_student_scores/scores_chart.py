"""
Get student scores from an API, work out the average and draw a bar chart.

Start mock_api.py first (or pass another URL that returns
[{"name": ..., "score": ...}, ...]).

Usage:
    python scores_chart.py
    python scores_chart.py http://some-other-host/students
"""

import sys

import matplotlib

matplotlib.use("Agg")  # no display needed, we only save a png
import matplotlib.pyplot as plt
import requests

DEFAULT_URL = "http://localhost:8000/students"
OUTPUT_FILE = "scores.png"


def fetch_scores(url):
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()

    students = []
    for item in resp.json():
        try:
            students.append((item["name"], float(item["score"])))
        except (KeyError, TypeError, ValueError):
            print(f"Skipping bad record: {item}")
    return students


def plot_scores(students, average):
    names = [s[0] for s in students]
    scores = [s[1] for s in students]

    plt.figure(figsize=(9, 5))
    bars = plt.bar(names, scores, color="steelblue")
    plt.axhline(average, color="red", linestyle="--", label=f"Average = {average:.2f}")

    for bar, score in zip(bars, scores):
        plt.text(bar.get_x() + bar.get_width() / 2, score + 1, f"{score:g}", ha="center")

    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.ylim(0, 110)
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_FILE)


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL

    try:
        students = fetch_scores(url)
    except requests.RequestException as err:
        print(f"Could not reach the API at {url}: {err}")
        print("Is mock_api.py running?")
        sys.exit(1)

    if not students:
        print("No valid scores returned, nothing to plot.")
        sys.exit(1)

    average = sum(score for _, score in students) / len(students)

    for name, score in students:
        print(f"{name:<10} {score:g}")
    print(f"\nAverage score: {average:.2f}")

    plot_scores(students, average)
    print(f"Chart saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
