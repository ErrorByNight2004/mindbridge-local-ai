import ijson
import json
import hashlib
from pathlib import Path
from collections import Counter

SOURCE = Path("research/cactus/raw/cactus.json")
REPORT_DIR = Path("research/cactus/reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_FILE = REPORT_DIR / "cactus_data_quality_audit.json"

FIELDS = [
    "thought",
    "patterns",
    "cbt_technique",
    "cbt_plan",
    "dialogue",
    "attitude",
    "intake_form"
]

present = Counter()
empty = Counter()
types = {field: Counter() for field in FIELDS}
length_stats = {
    field: {"count": 0, "total": 0, "min": None, "max": 0}
    for field in FIELDS if field != "patterns"
}

pattern_counts = Counter()
technique_counts = Counter()
attitude_counts = Counter()

seen_hashes = set()
duplicate_count = 0
record_count = 0
malformed_records = 0

print("Starting streaming CACTUS data-quality audit...")
print("Source:", SOURCE)
print("File size (MB):", round(SOURCE.stat().st_size / (1024 * 1024), 2))

with SOURCE.open("rb") as file:
    for record in ijson.items(file, "item"):

        record_count += 1

        if not isinstance(record, dict):
            malformed_records += 1
            continue

        canonical = json.dumps(
            record,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":")
        ).encode("utf-8")

        fingerprint = hashlib.sha256(canonical).digest()

        if fingerprint in seen_hashes:
            duplicate_count += 1
        else:
            seen_hashes.add(fingerprint)

        for field in FIELDS:
            if field not in record:
                continue

            present[field] += 1
            value = record[field]
            types[field][type(value).__name__] += 1

            if value is None or value == "" or value == []:
                empty[field] += 1

            if field in length_stats and isinstance(value, str):
                stats = length_stats[field]
                length = len(value)

                stats["count"] += 1
                stats["total"] += length
                stats["min"] = (
                    length if stats["min"] is None
                    else min(stats["min"], length)
                )
                stats["max"] = max(stats["max"], length)

        patterns = record.get("patterns")

        if isinstance(patterns, list):
            for pattern in patterns:
                if isinstance(pattern, str) and pattern.strip():
                    pattern_counts[pattern.strip()] += 1

        technique = record.get("cbt_technique")

        if isinstance(technique, str) and technique.strip():
            technique_counts[technique.strip()] += 1

        attitude = record.get("attitude")

        if isinstance(attitude, str) and attitude.strip():
            attitude_counts[attitude.strip()] += 1

        if record_count % 5000 == 0:
            print("Processed records:", record_count)

for field, stats in length_stats.items():
    if stats["count"]:
        stats["average"] = round(
            stats["total"] / stats["count"], 2
        )
    else:
        stats["average"] = None

report = {
    "dataset": "CACTUS",
    "source_file": SOURCE.name,
    "total_records": record_count,
    "unique_records": len(seen_hashes),
    "exact_duplicates": duplicate_count,
    "malformed_records": malformed_records,
    "field_quality": {
        field: {
            "present": present[field],
            "absent": record_count - present[field],
            "empty": empty[field],
            "types": dict(types[field])
        }
        for field in FIELDS
    },
    "string_length_statistics": length_stats,
    "cognitive_distortion_counts": dict(pattern_counts.most_common()),
    "cbt_technique_counts": dict(technique_counts.most_common()),
    "attitude_counts": dict(attitude_counts.most_common())
}

with REPORT_FILE.open("w", encoding="utf-8") as output:
    json.dump(report, output, indent=4, ensure_ascii=False)

print("\n===== STREAMING AUDIT SUMMARY =====")
print("Total records:", record_count)
print("Unique records:", len(seen_hashes))
print("Exact duplicates:", duplicate_count)
print("Malformed records:", malformed_records)

print("\n===== FIELD QUALITY =====")
for field in FIELDS:
    print("\n" + field)
    print("Present:", present[field])
    print("Absent:", record_count - present[field])
    print("Empty:", empty[field])
    print("Types:", dict(types[field]))

print("\n===== REPORT SAVED =====")
print(REPORT_FILE)
print("\nSource dataset was not modified.")
