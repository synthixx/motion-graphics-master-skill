#!/usr/bin/env python3
"""Read-only quality audit for a creator's video-performance CSV.
No video feature extraction, ranking, style inference or source modification.
"""
from __future__ import annotations
import argparse, csv, json, math, statistics, sys
from collections import defaultdict
from pathlib import Path

REQUIRED = ("file", "platform", "format")
METRICS = ("views", "saves", "shares", "avg_watch_pct", "follows")
GUIDANCE = ("Source-derived guidance, not a universal statistical rule: fewer than 8 "
            "matched videos are weak hints; 8-19 are exploratory hints; 20+ are more "
            "usable only when platform and format are comparable.")


def number(value):
    if value is None or not str(value).strip():
        return None
    try:
        result = float(str(value).strip().replace(",", ""))
    except ValueError:
        return None
    return result if math.isfinite(result) else None


def quartiles(values):
    values = sorted(values)
    if not values:
        return None, None, None
    if len(values) < 4:
        return values[0], statistics.median(values), values[-1]
    return (statistics.median(values[:len(values)//2]),
            statistics.median(values),
            statistics.median(values[(len(values)+1)//2:]))


def audit(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        headers = reader.fieldnames or []
        missing = [name for name in REQUIRED if name not in headers]
        if missing:
            raise ValueError("missing required columns: " + ", ".join(missing))
        rows = list(reader)

    groups, seen, duplicates = defaultdict(list), set(), []
    incomplete = 0
    for index, row in enumerate(rows, start=2):
        file_id = (row.get("file") or "").strip()
        platform = (row.get("platform") or "").strip()
        fmt = (row.get("format") or "").strip()
        if not file_id or not platform or not fmt:
            incomplete += 1
            continue
        if file_id in seen:
            duplicates.append({"row": index, "file": file_id})
        seen.add(file_id)
        groups[(platform, fmt)].append(row)

    reports = []
    for (platform, fmt), items in sorted(groups.items()):
        metrics, outliers = {}, []
        for metric in METRICS:
            values = [number(row.get(metric, "")) for row in items]
            present = [value for value in values if value is not None]
            q1, median, q3 = quartiles(present)
            if len(present) >= 4:
                spread = q3 - q1
                low, high = q1 - 1.5 * spread, q3 + 1.5 * spread
                for row, value in zip(items, values):
                    if value is not None and (value < low or value > high):
                        outliers.append({"file": row["file"], "metric": metric, "value": value})
            metrics[metric] = {
                "present": len(present), "missing": len(items)-len(present),
                "coverage": round(len(present)/len(items), 3) if items else 0,
                "median": median,
            }
        count = len(items)
        reports.append({
            "platform": platform, "format": fmt, "videos": count,
            "reliability_band": "weak_hint" if count < 8 else "exploratory_hint" if count < 20 else "larger_comparable_sample",
            "metrics": metrics, "outlier_flags": outliers,
        })

    return {
        "schema_version": 1, "input": Path(path).name, "total_rows": len(rows),
        "usable_rows": sum(map(len, groups.values())), "duplicate_file_rows": duplicates,
        "unmatched_or_incomplete_rows": incomplete, "groups": reports,
        "guidance": GUIDANCE,
        "limitations": [
            "No video analysis, performance ranking, correlation, causal inference or style recommendation is performed.",
            "Outlier flags are review prompts only; rows are never removed or changed.",
            "Metrics are not comparable across platforms or formats without a justified study design.",
            "Views can reflect distribution; saves, shares, watch time and follows are separate outcomes.",
            "The report does not establish that an editing choice caused an outcome.",
        ],
    }


def markdown(report):
    lines = ["# Taste dataset audit", "",
             "- Input: " + report["input"],
             "- Rows: " + str(report["total_rows"]) + " total, " + str(report["usable_rows"]) + " usable",
             "- Duplicate file rows: " + str(len(report["duplicate_file_rows"])),
             "- Incomplete rows: " + str(report["unmatched_or_incomplete_rows"]), "",
             "> " + report["guidance"], ""]
    for group in report["groups"]:
        lines += ["## " + group["platform"] + " / " + group["format"],
                  "- Videos: " + str(group["videos"]) + " (" + group["reliability_band"] + ")",
                  "| Metric | Present | Missing | Coverage | Median |",
                  "|---|---:|---:|---:|---:|"]
        for name, values in group["metrics"].items():
            med = values["median"] if values["median"] is not None else "n/a"
            lines.append("| " + name + " | " + str(values["present"]) + " | " +
                         str(values["missing"]) + " | " + str(round(values["coverage"]*100)) +
                         "% | " + str(med) + " |")
        lines += ["- Outlier flags for manual review: " + str(len(group["outlier_flags"])), ""]
    lines += ["## Limitations"] + ["- " + item for item in report["limitations"]] + [""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--json", type=Path)
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args(argv)
    try:
        result = audit(args.csv)
        rendered = markdown(result)
        if args.json:
            args.json.write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        if args.markdown:
            args.markdown.write_text(rendered+"\n", encoding="utf-8")
        if not args.json and not args.markdown:
            print(rendered)
        return 0
    except (OSError, ValueError, csv.Error) as exc:
        print("taste_dataset_audit.py: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
