"""Report differences between two JSON documents as JSON Lines."""

import argparse
import json
from pathlib import Path


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate object key: {key!r}")
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def read_json(path):
    try:
        with path.open(encoding="utf-8-sig") as source:
            return json.load(source, object_pairs_hook=unique_object,
                             parse_constant=invalid_constant)
    except (OSError, ValueError, RecursionError) as error:
        raise ValueError(f"{path}: {error}") from error


def differences(before, after, path=""):
    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(before.keys() | after.keys()):
            child = path + "/" + key.replace("~", "~0").replace("/", "~1")
            if key not in before:
                yield {"op": "add", "path": child, "after": after[key]}
            elif key not in after:
                yield {"op": "remove", "path": child, "before": before[key]}
            else:
                yield from differences(before[key], after[key], child)
    elif isinstance(before, list) and isinstance(after, list):
        for index, (previous, current) in enumerate(zip(before, after)):
            yield from differences(previous, current, f"{path}/{index}")
        for index in range(len(after), len(before)):
            yield {"op": "remove", "path": f"{path}/{index}", "before": before[index]}
        for index in range(len(before), len(after)):
            yield {"op": "add", "path": f"{path}/{index}", "after": after[index]}
    elif type(before) is not type(after) or before != after:
        yield {"op": "replace", "path": path, "before": before, "after": after}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        before = read_json(args.before)
        after = read_json(args.after)
        report = [json.dumps(change, allow_nan=False) for change in differences(before, after)]
    except (ValueError, RecursionError) as error:
        parser.error(str(error))
    for line in report:
        print(line)
    return int(bool(report))


if __name__ == "__main__":
    raise SystemExit(main())
