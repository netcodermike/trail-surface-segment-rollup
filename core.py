"""Summarize surveyed trail surfaces without double-counting distance."""

from collections import defaultdict
from decimal import Decimal


def distance(value, name):
    if type(value) not in (int, Decimal) or not 0 <= value <= 1_000_000:
        raise ValueError(f"{name} must be a distance from 0 to 1,000,000 meters")
    mm = value * 1000
    if mm != int(mm):
        raise ValueError(f"{name} must be recorded to a whole millimeter")
    return int(mm)


def label(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be nonempty text")
    return value


def analyze(data):
    length = distance(data.get("length_m"), "length_m")
    if length == 0 or not isinstance(data.get("segments"), list):
        raise ValueError("provide a positive length_m and a segments list")
    events = defaultdict(list, {0: [], length: []})
    ids = set()
    for row in data["segments"]:
        if not isinstance(row, dict):
            raise ValueError("each segment must be an object")
        name = label(row.get("id"), "segment id")
        surface = label(row.get("surface"), "surface")
        start = distance(row.get("from_m"), "from_m")
        end = distance(row.get("to_m"), "to_m")
        if name in ids or not 0 <= start < end <= length:
            raise ValueError("segments need unique IDs and positive spans inside the trail")
        ids.add(name)
        events[start].append((name, surface))
        events[end].append((name, None))

    active = {}
    totals = defaultdict(int)
    gaps = []
    overlaps = []
    conflicted = 0
    boundaries = sorted(events)
    for start, end in zip(boundaries, boundaries[1:]):
        for name, surface in events[start]:
            if surface is None:
                del active[name]
            else:
                active[name] = surface
        span = end - start
        record = {"from_m": start / 1000, "to_m": end / 1000, "length_m": span / 1000}
        surfaces = sorted(set(active.values()))
        if not surfaces:
            gaps.append(record)
        elif len(surfaces) == 1:
            totals[surfaces[0]] += span
        else:
            conflicted += span
        if len(active) > 1:
            overlaps.append({**record, "segments": sorted(active), "surfaces": surfaces})
    covered = sum(totals.values())
    return {"length_m": length / 1000, "by_surface_m": {k: v / 1000 for k, v in sorted(totals.items())},
            "classified_m": covered / 1000, "conflicted_m": conflicted / 1000,
            "gap_m": (length - covered - conflicted) / 1000, "gaps": gaps, "overlaps": overlaps}


def render(report):
    lines = [f'Trail: {report["length_m"]:g} m | Classified: {report["classified_m"]:g} m',
             f'Conflicting surfaces: {report["conflicted_m"]:g} m | Gaps: {report["gap_m"]:g} m', ""]
    for name, size in report["by_surface_m"].items():
        lines.append(f"  {name}: {size:g} m")
    lines.append("")
    lines.extend(f'Gap {item["from_m"]:g} to {item["to_m"]:g} m' for item in report["gaps"])
    for item in report["overlaps"]:
        names = ", ".join(item["segments"])
        surfaces = ", ".join(item["surfaces"])
        lines.append(f'Overlap {item["from_m"]:g} to {item["to_m"]:g} m: {names} ({surfaces})')
    return "\n".join(lines)
