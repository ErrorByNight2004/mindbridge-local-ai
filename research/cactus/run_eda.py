import ijson
import json
from pathlib import Path
from collections import Counter
import matplotlib.pyplot as plt

SOURCE = Path("research/cactus/processed/cactus_cleaned.json")
OUTPUT = Path("research/cactus/reports/eda")
OUTPUT.mkdir(parents=True, exist_ok=True)

print("Starting CACTUS Exploratory Data Analysis...")

patterns = Counter()
techniques = Counter()
attitudes = Counter()
thought_lengths = []
dialogue_lengths = []
pattern_counts_per_record = Counter()
total_records = 0

with SOURCE.open("rb") as file:
    for record in ijson.items(file, "item"):
        total_records += 1

        thought = record.get("thought", "")
        dialogue = record.get("dialogue", "")
        pattern_list = record.get("patterns", [])

        if isinstance(thought, str):
            thought_lengths.append(len(thought))

        if isinstance(dialogue, str):
            dialogue_lengths.append(len(dialogue))

        if isinstance(pattern_list, list):
            valid_patterns = [
                p.strip() for p in pattern_list
                if isinstance(p, str) and p.strip()
            ]
            patterns.update(valid_patterns)
            pattern_counts_per_record[len(valid_patterns)] += 1

        technique = record.get("cbt_technique")
        if isinstance(technique, str):
            techniques[technique] += 1

        attitude = record.get("attitude")
        if isinstance(attitude, str):
            attitudes[attitude.strip().capitalize()] += 1

print("Records analysed:", total_records)

plt.rcParams.update({
    "figure.figsize": (12, 7),
    "axes.titlesize": 16,
    "axes.labelsize": 11,
    "font.size": 10,
    "figure.facecolor": "white",
    "axes.facecolor": "#F7F9FC",
    "axes.spines.top": False,
    "axes.spines.right": False
})

def save_bar(counter, title, xlabel, ylabel, filename, top_n=None):
    data = counter.most_common(top_n)
    labels = [item[0] for item in data]
    values = [item[1] for item in data]

    fig, ax = plt.subplots(figsize=(12, 7))
    bars = ax.barh(labels[::-1], values[::-1])

    ax.set_title(title, fontweight="bold", pad=16)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)

    for bar, value in zip(bars, values[::-1]):
        ax.text(
            bar.get_width() + max(values) * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{value:,}",
            va="center",
            fontsize=9
        )

    fig.tight_layout()
    fig.savefig(OUTPUT / filename, dpi=300, bbox_inches="tight")
    plt.close(fig)

# 1. Cognitive distortion frequency
save_bar(
    patterns,
    "Cognitive Distortion Pattern Frequency",
    "Number of label occurrences",
    "Cognitive distortion",
    "01_cognitive_distortions.png",
    11
)

# 2. CBT technique distribution
save_bar(
    techniques,
    "CBT Technique Distribution",
    "Number of records",
    "CBT technique",
    "02_cbt_techniques.png",
    25
)

# 3. Attitude distribution
fig, ax = plt.subplots(figsize=(9, 7))
labels = list(attitudes.keys())
values = list(attitudes.values())

ax.pie(
    values,
    labels=labels,
    autopct="%1.1f%%",
    startangle=90,
    wedgeprops={"edgecolor": "white", "linewidth": 2}
)
ax.set_title("Attitude Distribution", fontweight="bold", pad=16)
fig.tight_layout()
fig.savefig(OUTPUT / "03_attitude_distribution.png", dpi=300)
plt.close(fig)

# 4. Thought length distribution
fig, ax = plt.subplots(figsize=(11, 6))
ax.hist(thought_lengths, bins=30, edgecolor="white")
ax.set_title("Distribution of Thought Statement Lengths", fontweight="bold")
ax.set_xlabel("Characters per thought")
ax.set_ylabel("Number of records")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUTPUT / "04_thought_length.png", dpi=300)
plt.close(fig)

# 5. Dialogue length distribution
fig, ax = plt.subplots(figsize=(11, 6))
ax.hist(dialogue_lengths, bins=30, edgecolor="white")
ax.set_title("Distribution of Dialogue Lengths", fontweight="bold")
ax.set_xlabel("Characters per dialogue")
ax.set_ylabel("Number of records")
ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUTPUT / "05_dialogue_length.png", dpi=300)
plt.close(fig)

# 6. Number of patterns per record
fig, ax = plt.subplots(figsize=(10, 6))
labels = sorted(pattern_counts_per_record)
values = [pattern_counts_per_record[k] for k in labels]

bars = ax.bar(labels, values, edgecolor="white")
ax.set_title("Cognitive Distortion Labels per Record", fontweight="bold")
ax.set_xlabel("Number of labels in a record")
ax.set_ylabel("Number of records")
ax.set_xticks(labels)
ax.grid(axis="y", alpha=0.25)

for bar, value in zip(bars, values):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        f"{value:,}",
        ha="center",
        va="bottom",
        fontsize=9
    )

fig.tight_layout()
fig.savefig(OUTPUT / "06_patterns_per_record.png", dpi=300)
plt.close(fig)

def numeric_summary(values):
    values = sorted(values)
    n = len(values)

    def percentile(p):
        if not values:
            return None
        index = (n - 1) * p
        lower = int(index)
        upper = min(lower + 1, n - 1)
        fraction = index - lower
        return round(
            values[lower] * (1 - fraction) +
            values[upper] * fraction, 2
        )

    return {
        "count": n,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
        "mean": round(sum(values) / n, 2) if n else None,
        "median": percentile(0.5),
        "p90": percentile(0.9)
    }

summary = {
    "dataset": "CACTUS",
    "records_analysed": total_records,
    "cognitive_distortion_occurrences": dict(patterns.most_common()),
    "cbt_technique_records": dict(techniques.most_common()),
    "attitude_distribution": dict(attitudes),
    "thought_length_statistics": numeric_summary(thought_lengths),
    "dialogue_length_statistics": numeric_summary(dialogue_lengths),
    "patterns_per_record": dict(pattern_counts_per_record)
}

with (OUTPUT / "eda_summary.json").open("w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4, ensure_ascii=False)

print("\n===== EDA COMPLETE =====")
print("Records analysed:", total_records)
print("Charts generated: 6")
print("Output folder:", OUTPUT)
print("Summary:", OUTPUT / "eda_summary.json")

for image in sorted(OUTPUT.glob("*.png")):
    print(image.name, "|", round(image.stat().st_size / 1024, 1), "KB")
