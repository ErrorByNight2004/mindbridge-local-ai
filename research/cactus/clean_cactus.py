import ijson
import json
from pathlib import Path
from collections import Counter

SOURCE = Path("research/cactus/raw/cactus.json")
OUTPUT_DIR = Path("research/cactus/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT = OUTPUT_DIR / "cactus_cleaned.json"
LOG = OUTPUT_DIR / "cactus_cleaning_log.json"

# Only confirmed spelling, capitalisation and punctuation corrections.
TECHNIQUE_MAP = {
    "Reality testing": "Reality Testing",
    "Alternative perspective": "Alternative Perspective",
    "Problem-solving Skills Training": "Problem-Solving Skills Training",
    "Effciency Evaluation": "Efficiency Evaluation",
    "Efficieny Evaluation": "Efficiency Evaluation",
    "Alternaitve Perspective": "Alternative Perspective",
    "Alternative Perspective.": "Alternative Perspective",
    "Changing Rules to Wishes.": "Changing Rules to Wishes",
    "Chaging Rule to Wishes": "Changing Rules to Wishes"
}

total = 0
changed = Counter()
original_labels = Counter()
cleaned_labels = Counter()

print("Starting conservative dataset cleaning...")
print("Original:", SOURCE)
print("Output:", OUTPUT)

with SOURCE.open("rb") as source, OUTPUT.open(
    "w", encoding="utf-8"
) as destination:

    destination.write("[\n")
    first_record = True

    for record in ijson.items(source, "item"):
        total += 1

        if not isinstance(record, dict):
            raise ValueError(
                f"Unexpected non-object record at position {total}"
            )

        technique = record.get("cbt_technique")

        if isinstance(technique, str):
            original_labels[technique] += 1
            corrected = TECHNIQUE_MAP.get(technique, technique)

            if corrected != technique:
                changed[f"{technique} -> {corrected}"] += 1
                record["cbt_technique"] = corrected

            cleaned_labels[record["cbt_technique"]] += 1

        if not first_record:
            destination.write(",\n")

        json.dump(
            record,
            destination,
            ensure_ascii=False,
            separators=(",", ":")
        )
        first_record = False

    destination.write("\n]\n")

log = {
    "dataset": "CACTUS",
    "source_file": str(SOURCE),
    "processed_file": str(OUTPUT),
    "records_processed": total,
    "records_modified": sum(changed.values()),
    "technique_label_corrections": dict(changed),
    "original_unique_technique_labels": len(original_labels),
    "cleaned_unique_technique_labels": len(cleaned_labels),
    "ambiguous_labels_left_unchanged": [
        "Behavior Experiment",
        "Behavioral Experiment",
        "Alternate Perspective",
        "Reframes: Alternative Perspective",
        "compound technique labels"
    ],
    "raw_dataset_modified": False
}

with LOG.open("w", encoding="utf-8") as file:
    json.dump(log, file, indent=4, ensure_ascii=False)

print("\n===== CLEANING SUMMARY =====")
print("Records processed:", total)
print("Technique corrections:", sum(changed.values()))
print("Original unique technique labels:", len(original_labels))
print("Cleaned unique technique labels:", len(cleaned_labels))

print("\n===== CORRECTIONS =====")
for correction, count in changed.items():
    print(f"{correction}: {count}")

print("\nCleaned dataset:", OUTPUT)
print("Cleaning log:", LOG)
print("Original raw dataset was not modified.")
