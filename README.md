<div align="center">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/SchemaDriftFolio/actions/workflows/ci.yml)

<img src="assets/banner.svg" alt="SchemaDriftFolio · The array stayed. Its values changed." width="100%">

**Compare field presence and value types across JSON samples, including fields nested inside arrays.**

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## One-minute demo

Both versions still have an `items` array in every row. Its quantities changed from integers to strings. A container-only check would miss this import regression.

From the checkout with Python 3.11 or later

```bash
python schemadriftfolio.py examples/arrays.json --json
```

[Input](examples/arrays.json) → [Full report](examples/arrays.report.json) · `REVIEW` · exit `1`.

<img src="assets/concept.svg" alt="The quantity appears in one of two rows in each version. Its type changes from integer to string at /items/*/qty." width="100%">

> Check the import step for string conversion. With array inspection on, a row with several quantities still counts once toward field presence.

<details>
<summary>Inspect the JSON example</summary>

Input

```json
{"before":[{"items":[{"qty":2},{"qty":3}]},{"items":[]}],"after":[{"items":[{"qty":"2"},{"qty":"3"}]},{"items":[]}],"inspect_arrays":true}
```

Reported `summary`

```json
{"before_rows":2,"after_rows":2,"field_paths":3,"changed_fields":1}
```

</details>

## Why presence is 0.5 on both sides

With `inspect_arrays: true`, `/items/*/qty` represents the quantity at any element position. Two occurrences in row 0 count as one row. Row 1 has an empty array, so the field is present in one of two rows. The first witness index for each type is zero-based. A type change always triggers review, regardless of `presence_tolerance`.

The expanded notation uses `*` for array elements and `~2` for a literal asterisk in an object key, alongside `~0` for a tilde and `~1` for a slash. It deliberately ignores item order and multiplicity. Keep the option off for the original object-only profile.

## Why SchemaDriftFolio?

- A field changes type.
- Nulls appear in a previously complete column.
- A nested key becomes rare.

## How it works

Compare observed field type sets, nulls and presence rates across versioned samples, with representative row indices and bounded nested traversal. Unlike full schema validators, a contract need not already exist.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python schemadriftfolio.py examples/clean.json
python -m pip install .
schemadriftfolio examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
schemadriftfolio examples/flagged.json
```

<img src="assets/demo.svg" alt="SchemaDriftFolio terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from schemadriftfolio import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["after"][0]["a"] = "2"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "before_rows": 1,
  "after_rows": 1,
  "field_paths": 3,
  "changed_fields": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
schemadriftfolio examples/clean.json --json > report.json
```

## Input and output

before, after: arrays of JSON objects. optional presence_tolerance in [0,1]. Paths use JSON Pointer escaping. Arrays default to a single field. Enable `inspect_arrays` to profile elements with the wildcard convention above.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `before` | array (1) | array (1) |
| `after` | array (1) | array (1) |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `before_rows` | `1` | `1` |
| `after_rows` | `1` | `1` |
| `field_paths` | `3` | `4` |
| `changed_fields` | `0` | `3` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
schemadriftfolio [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Observed types are sample-dependent; matching samples are not proof of production compatibility.

## Related projects

[pandera](https://github.com/unionai-oss/pandera). Pandera validates explicit dataframe contracts; this tool compares observed nested JSON types, presence and row witnesses without a prewritten contract.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
