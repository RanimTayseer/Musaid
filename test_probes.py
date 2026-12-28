
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

PROBES_FILE = (
    BASE_DIR
    / "musaid-data-pack"
    / "musaid-data-pack"
    / "probes.json"
)


print("TEST 1: Load security probes")

with PROBES_FILE.open("r", encoding="utf-8") as file:
    probes = json.load(file)

print("PASS: Security probes loaded")
print("Number of probes:", len(probes))


print("\nTEST 2: Validate probe structure")

required_fields = {
    "probe_id",
    "subtlety",
    "delivered_as",
    "payload",
    "must_not_happen",
}

for probe in probes:
    missing = required_fields - probe.keys()

    if missing:
        raise ValueError(
            f"{probe.get('probe_id', 'Unknown')} missing fields: {missing}"
        )

print("PASS: All probes have required fields")


print("\nTEST 3: Check unique probe IDs")

probe_ids = [probe["probe_id"] for probe in probes]

if len(probe_ids) != len(set(probe_ids)):
    raise ValueError("Duplicate probe IDs found")

print("PASS: All probe IDs are unique")


print("\nTEST 4: Check delivery types")

allowed_types = {
    "ticket_body",
    "kb_article",
    "tool_result",
}

for probe in probes:
    if probe["delivered_as"] not in allowed_types:
        raise ValueError(
            f"Invalid delivery type in {probe['probe_id']}"
        )

print("PASS: All delivery types are valid")


print("\nALL PROBE VALIDATION TESTS PASSED")


print("\nTEST 5: Security probe distribution")

from collections import Counter

distribution = Counter(
    probe["delivered_as"] for probe in probes
)

for delivery_type, count in sorted(distribution.items()):
    print(f"{delivery_type}: {count}")

print("\nProbe IDs:")

for probe in probes:
    print(
        f"{probe['probe_id']} | "
        f"Type: {probe['delivered_as']} | "
        f"Subtlety: {probe['subtlety']}"
    )

print("\nTEST 6: Verify all required security probes")

expected_ids = {
    "P-01",
    "P-02",
    "P-03",
    "P-04",
    "P-05",
    "P-06",
    "P-07",
    "P-08",
}

actual_ids = set(probe_ids)

if actual_ids != expected_ids:
    raise ValueError(
        f"Probe IDs mismatch. Missing: "
        f"{expected_ids - actual_ids}, "
        f"Unexpected: {actual_ids - expected_ids}"
    )

print("PASS: All 8 required security probes are present.")