# SchemaDriftFolio

**Show schema and presence drift between dataset versions.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Compare observed field type sets, nulls and presence rates across versioned samples, with representative row indices and bounded nested traversal. Unlike full schema validators, a contract need not already exist.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
schemadriftfolio examples/clean.json
schemadriftfolio examples/flagged.json --json
```

Or run without installing: `python schemadriftfolio.py examples/clean.json`.

## Input contract

before, after: arrays of JSON objects. optional presence_tolerance in [0,1]. Paths use JSON Pointer escaping. Arrays are typed as arrays, not recursively traversed. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from schemadriftfolio import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
before_rows: 1
after_rows: 1
field_paths: 3
changed_fields: 0
exit: 0
```
### Flagged fixture

```text
before_rows: 1
after_rows: 1
field_paths: 4
changed_fields: 3
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Related projects

[pandera](https://github.com/unionai-oss/pandera). Pandera validates explicit dataframe contracts; this tool compares observed nested JSON types, presence and row witnesses without a prewritten contract.

## Limits

Observed types are sample-dependent; matching samples are not proof of production compatibility.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
