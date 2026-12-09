"""Load a JSON fixture and display the project's report."""

import argparse
from decimal import Decimal, DecimalException
import json
from pathlib import Path

from core import analyze, render, render_csv


def object_from_pairs(items):
    data = {}
    for key, value in items:
        if key in data:
            raise ValueError(f"duplicate JSON key {key}")
        data[key] = value
    return data


def invalid_constant(value):
    raise ValueError(f"invalid JSON number {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="write the complete structured result")
    output.add_argument("--csv", action="store_true", help="export all consecutive trail spans")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"), parse_float=Decimal,
                          object_pairs_hook=object_from_pairs, parse_constant=invalid_constant)
        if not isinstance(data, dict):
            raise ValueError("the input must be a JSON object")
        report = analyze(data, include_spans=args.csv)
    except (OSError, ValueError, DecimalException, OverflowError) as error:
        parser.error(str(error))
    if args.csv:
        print(render_csv(report), end="")
    else:
        print(json.dumps(report, indent=2, allow_nan=False) if args.json else render(report))


if __name__ == "__main__":
    main()
