"""Regression cases for arrays."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import schemadriftfolio as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="arrays"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class ArraysTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("arrays.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "arrays.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def test_once_per_document(self):
        (change,) = check(presence_tolerance=1)["details"]["changes"]
        self.assertEqual(
            change,
            {
                "path": "/items/*/qty",
                "before_presence": 0.5,
                "after_presence": 0.5,
                "before_types": {"int": 0},
                "after_types": {"string": 0},
            },
        )
        self.assertTrue(check(inspect_arrays=False)["ok"])

    def test_wildcard_and_literal_key_never_collide(self):
        before = [{"x": {"*": 1}}, {"x": [2]}]
        after = [{"x": {"*": "1"}}, {"x": [2]}]
        (change,) = check(before=before, after=after)["details"]["changes"]
        self.assertEqual(change["path"], "/x/~2")

    def test_mixed_types_and_nested_arrays(self):
        result = check(before=[{"a": [[False, None, 2]]}], after=[{"a": [[None, 2]]}])
        (change,) = result["details"]["changes"]
        self.assertEqual(change["path"], "/a/*/*")
        self.assertEqual(change["before_types"], {"bool": 0, "null": 0, "int": 0})
        self.assertEqual(change["after_types"], {"null": 0, "int": 0})

    def test_limit_and_option(self):
        values = 0
        for _ in range(55):
            values = [values]
        with self.assertRaisesRegex(ValueError, "depth"):
            check(before=[{"x": values}])
        with self.assertRaises(ValueError):
            check(inspect_arrays=1)
