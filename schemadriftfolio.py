"""Show schema and presence drift between dataset versions."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _finite_float(value):
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError(f"number out of range: {value}")
    return parsed


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "SchemaDriftFolio"
TAGLINE = "Show schema and presence drift between dataset versions."


def _shape(records, inspect_arrays):
    """Profile field presence once per source row, including repeated array items."""
    info = {}
    names = {
        type(None): "null",
        bool: "bool",
        int: "int",
        float: "float",
        str: "string",
        list: "array",
        dict: "object",
    }

    def visit(value, path, index, depth):
        if depth > 50 and (isinstance(value, dict) or (inspect_arrays and isinstance(value, list))):
            raise ValueError("nested depth exceeds 50")
        kind = names.get(type(value))
        if kind is None:
            raise ValueError("not a JSON value")
        if path:
            item = info.setdefault(path, {"present": 0, "types": {}, "last": None})
            if item["last"] != index:
                item["present"] += 1
                item["last"] = index
            item["types"].setdefault(kind, index)
        if isinstance(value, dict):
            for key, child in value.items():
                if not isinstance(key, str):
                    raise ValueError("object keys must be strings")
                token = key.replace("~", "~0").replace("/", "~1")
                if inspect_arrays:
                    token = token.replace("*", "~2")
                visit(child, path + "/" + token, index, depth + 1)
        elif inspect_arrays and isinstance(value, list):
            for child in value:
                visit(child, path + "/*", index, depth + 1)

    if not records:
        raise ValueError("both datasets must be nonempty")
    for index, record in enumerate(records):
        visit(record, "", index, 0)
    return info


def analyze(data, base_dir):
    tol = num(data.get("presence_tolerance", 0))
    if not 0 <= tol <= 1:
        raise ValueError("presence tolerance out of range")

    inspect_arrays = data.get("inspect_arrays", False)
    if not isinstance(inspect_arrays, bool):
        raise ValueError("inspect_arrays must be a boolean")
    a, b = rows(data, "before"), rows(data, "after")
    x, y = _shape(a, inspect_arrays), _shape(b, inspect_arrays)
    changes = []
    for k in sorted(x.keys() | y.keys()):
        lhs = x.get(k, {"present": 0, "types": {}})
        rhs = y.get(k, {"present": 0, "types": {}})
        lp = lhs["present"] / len(a)
        rp = rhs["present"] / len(b)
        if lhs["types"].keys() != rhs["types"].keys() or abs(lp - rp) > tol + 1e-12:
            changes.append(
                {
                    "path": k,
                    "before_presence": lp,
                    "after_presence": rp,
                    "before_types": lhs["types"],
                    "after_types": rhs["types"],
                }
            )
    return report(
        not changes,
        {
            "before_rows": len(a),
            "after_rows": len(b),
            "field_paths": len(x.keys() | y.keys()),
            "changed_fields": len(changes),
        },
        {"changes": changes},
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
            parse_float=_finite_float,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
