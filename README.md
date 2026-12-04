# JSON Config Diff

Compare two UTF-8 JSON files without noise from whitespace or object key order. Each change is printed as a JSON Lines record with a JSON Pointer path. The empty path refers to the root.

```sh
python json_config_diff.py before.json after.json
```

Requires Python 3.10 or later and no external packages. Arrays are compared by index. Numeric representations parsed as different Python types, such as 1 and 1.0, count as changes. Duplicate object keys are rejected. Output is a review report. It is not a JSON Patch.

Exit codes are 0 for equal files, 1 for differences, and 2 for invalid input or arguments. The tool prints changed values, so review the report before sharing it if the files contain secrets.
