<div align="center">

<img src="assets/banner.zh-CN.svg" alt="SchemaDriftFolio · 数据版本间的字段类型、空值和出现率变化定位" width="100%">

**检测对象数组内部发生的字段类型变化。**

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/SchemaDriftFolio/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

**一分钟试跑** · Python 3.11+ · 在仓库根目录运行 · 只需标准库

两版数据每行都有 `items` 数组，但其中的数量从整数变成了字符串。只检查数组本身会漏掉这次导入变化。

```bash
python schemadriftfolio.py examples/arrays.json --json
```

[输入](examples/arrays.json) → [完整报告](examples/arrays.report.json)，`REVIEW`，退出码 `1`。

输入

```json
{"before":[{"items":[{"qty":2},{"qty":3}]},{"items":[]}],"after":[{"items":[{"qty":"2"},{"qty":"3"}]},{"items":[]}],"inspect_arrays":true}
```

报告中的 `summary`

```json
{"before_rows":2,"after_rows":2,"field_paths":3,"changed_fields":1}
```

## 为什么两边的出现率都是 0.5

启用 `inspect_arrays: true` 后，`/items/*/qty` 表示任意数组元素的数量。第 0 行虽出现两次，分子仍只计一行。第 1 行是空数组，因此出现率为 1/2。每种类型的首个证据行号从 0 开始。即使放宽 `presence_tolerance`，类型变化仍会触发复核。

扩展路径用 `*` 代表数组元素，实际键名中的星号写作 `~2`，波浪号和斜杠分别写作 `~0` 和 `~1`。这种统计忽略元素顺序和重复次数。关闭选项时沿用原有的对象字段统计。

## 为什么用 SchemaDriftFolio

- 字段类型变化。
- 原先完整的列出现空值。
- 嵌套键的出现率下降。

<img src="assets/concept.zh-CN.svg" alt="通过与复核样例的字段对照 · changed_fields" width="100%">

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python schemadriftfolio.py examples/clean.json
python -m pip install .
schemadriftfolio examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
schemadriftfolio examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="SchemaDriftFolio 两组示例的终端输出及退出码 0 和 1" width="100%">

## 工作原理

before 与 after 都是 JSON 对象数组。按转义后的 JSON Pointer 汇总类型、空值和出现率，presence_tolerance 在 [0,1] 内。默认将数组作为整体统计，启用 `inspect_arrays` 后按上方通配路径继续检查。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "before_rows": 1,
  "after_rows": 1,
  "field_paths": 3,
  "changed_fields": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
schemadriftfolio examples/clean.json --json > report.json
```

## 输入与输出

输入为 UTF-8 JSON 对象。各字段的约束见上方工作原理。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `before` | 数组 (1) | 数组 (1) |
| `after` | 数组 (1) | 数组 (1) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `before_rows` | `1` | `1` |
| `after_rows` | `1` | `1` |
| `field_paths` | `3` | `4` |
| `changed_fields` | `0` | `3` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
schemadriftfolio [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

样本一致不能证明所有生产数据都兼容。

## 开发验证

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
