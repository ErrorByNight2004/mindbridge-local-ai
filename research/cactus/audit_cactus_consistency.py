import ijson
import json
import re
from pathlib import Path
from collections import Counter, defaultdict

SOURCE = Path("research/cactus/raw/cactus.json")
OUTPUT = Path("research/cactus/reports/cactus_consistency_audit.json")

ATTITUDES = {"positive", "negative", "neutral"}

text_fields = [
    "thought", "cbt_technique", "cbt_plan",
    "dialogue", "attitude", "intake_form"
]

blank_counts = Counter()
empty_pattern_lists = 0
invalid_pattern_entries = 0
unexpected_attitudes = Counter()
techniques = Counter()
patterns = Counter()
technique_variants = defaultdict(Counter)
pattern_variants = defaultdict(Counter)
total_records = 0

def normalize(value):
    return re.sub(r"\s+", " ", value.strip()).casefold()

print("Starting detailed consistency audit...")

with SOURCE.open("rb") as file:
    for record in ijson.items(file, "item"):
        total_records += 1

        for field in text_fields:
            value = record.get(field)

            if isinstance(value, str) and not value.strip():
                blank_counts[field] += 1

        attitude = record.get("attitude")

        if isinstance(attitude, str):
            cleaned = attitude.strip()
            if cleaned.casefold() not in ATTITUDES:
                unexpected_attitudes[cleaned] += 1

        technique = record.get("cbt_technique")

        if isinstance(technique, str):
            techniques[technique.strip()] += 1
            technique_variants[normalize(technique)][technique] += 1

        pattern_list = record.get("patterns")

        if isinstance(pattern_list, list):
            if not pattern_list:
                empty_pattern_lists += 1

            for pattern in pattern_list:
                if not isinstance(pattern, str) or not pattern.strip():
                    invalid_pattern_entries += 1
                    continue

                patterns[pattern.strip()] += 1
                pattern_variants[normalize(pattern)][pattern] += 1

        if total_records % 5000 == 0:
            print("Checked:", total_records)

technique_collisions = {
    key: dict(values)
    for key, values in technique_variants.items()
    if len(values) > 1
}

pattern_collisions = {
    key: dict(values)
    for key, values in pattern_variants.items()
    if len(values) > 1
}

report = {
    "total_records": total_records,
    "blank_text_fields": dict(blank_counts),
    "empty_pattern_lists": empty_pattern_lists,
    "invalid_pattern_entries": invalid_pattern_entries,
    "unexpected_attitudes": dict(unexpected_attitudes),
    "unique_technique_labels": len(techniques),
    "unique_pattern_labels": len(patterns),
    "technique_label_frequencies": dict(techniques.most_common()),
    "pattern_label_frequencies": dict(patterns.most_common()),
    "technique_normalization_collisions": technique_collisions,
    "pattern_normalization_collisions": pattern_collisions
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open("w", encoding="utf-8") as f:
    json.dump(report, f, indent=4, ensure_ascii=False)

print("\n===== CONSISTENCY AUDIT SUMMARY =====")
print("Records:", total_records)
print("Blank text fields:", dict(blank_counts))
print("Empty pattern lists:", empty_pattern_lists)
print("Invalid pattern entries:", invalid_pattern_entries)
print("Unexpected attitudes:", dict(unexpected_attitudes))
print("Unique CBT techniques:", len(techniques))
print("Unique cognitive pattern labels:", len(patterns))
print("Technique naming collisions:", len(technique_collisions))
print("Pattern naming collisions:", len(pattern_collisions))
print("\nReport saved:", OUTPUT)
print("Original dataset was not modified.")
