"""Emit a deterministic TSV lookup for the frozen backlog at this checkout."""

import csv
import gzip
import json
from pathlib import Path
import sys


def build(root):
    with gzip.open(root / "scope.jsonl.gz", "rt") as stream:
        scope = dict(map(json.loads, stream))
    findings = {}
    for path in sorted((root / "batches").glob("*.json")):
        batch = json.loads(path.read_text())
        for number, row in enumerate(batch if isinstance(batch, list) else batch["items"]):
            subject = row.get("id") or row.get("stable_id")
            if subject in scope:
                findings.setdefault(subject, []).append((path.name, number, row))
    pair_data = json.loads((root / "archive-command-pairs.json").read_text())
    locators = {locator: subject for subject, locations in scope.items() for locator in locations}
    aliases = {}
    for left, right in pair_data["pairs"]:
        a = locators.get(f"commands_quarantine/quarantined/{left}")
        b = locators.get(f"deleted_commands/{right}")
        if a and b and a != b:
            aliases[a], aliases[b] = b, a
    return scope, findings, aliases


if __name__ == "__main__":
    scope, findings, aliases = build(Path(__file__).resolve().parent)
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(("id", "category", "status", "publisher_ready", "finding", "frozen_locators", "exact_archive_peer"))
    for subject, locations in sorted(scope.items()):
        records = findings.get(subject, [])
        writer.writerow((
            subject, subject.split(":", 1)[0], "finding" if records else "open",
            int(any(row.get("readiness_credit") == 1 for _, _, row in records)),
            ",".join(f"batches/{name}#{number}" for name, number, _ in records),
            ",".join(locations), aliases.get(subject, ""),
        ))
