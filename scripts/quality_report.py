"""Convert this repository's JUnit and coverage XML into a portable HTML report."""
import argparse
from collections import Counter
from dataclasses import dataclass, field
from html import escape
import math
from pathlib import Path
import xml.etree.ElementTree as ET

LABELS = {"passed": "通过", "skipped": "跳过", "failure": "断言失败", "error": "执行错误"}
RANK = {status: index for index, status in enumerate(LABELS)}


@dataclass
class Case:
    suite: str
    name: str
    seconds: float = 0.0
    status: str = "passed"
    details: list[str] = field(default_factory=list)


def read_cases(path):
    root = ET.parse(path).getroot()
    if root.tag not in {"testsuite", "testsuites"}:
        raise ValueError("不是 JUnit 测试报告")
    cases = {}
    for node in root.iter("testcase"):
        key = (node.get("classname", "default"), node.attrib["name"])
        case = cases.setdefault(key, Case(*key))
        seconds = float(node.get("time", "0"))
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError("测试时长无效")
        case.seconds += seconds
        for child in node:
            if child.tag in {"failure", "error", "skipped"}:
                if RANK[child.tag] > RANK[case.status]:
                    case.status = child.tag
                reason = (child.text or child.get("message", "")).strip()
                # 不复制 captured stdout / stderr 或长篇堆栈。
                case.details.append(f"{LABELS[child.tag]}：{reason[:1800]}")
    return sorted(cases.values(), key=lambda c: (-RANK[c.status], c.suite, c.name))


def read_coverage(path):
    root = ET.parse(path).getroot()
    if root.tag != "coverage":
        raise ValueError("不是覆盖率 XML")
    files = []
    for node in root.findall("./packages/package/classes/class"):
        filename = node.attrib["filename"]
        lines = node.findall("./lines/line")
        files.append((filename, sum(int(line.attrib["hits"]) > 0 for line in lines), len(lines)))
    return sorted(files)


def render(cases, files, exit_code, threshold=90):
    counts = Counter(case.status for case in cases)
    covered = sum(row[1] for row in files)
    lines = sum(row[2] for row in files)
    percent = 100 * covered / lines if lines else 0.0
    ok = (
        exit_code == 0 and counts["passed"] > 0
        and not (counts["failure"] or counts["error"]) and lines > 0
        and percent >= threshold
    )
    gate = "通过" if ok else "未通过"
    state = "good" if ok else "bad"
    coverage = f"{percent:.1f}%" if lines else "无数据"
    cards = "".join(
        f'<div class="card"><span>{label}</span><strong>{value}</strong></div>'
        for label, value in [
            ("测试用例", len(cases)), ("通过", counts["passed"]),
            ("失败 / 错误", counts["failure"] + counts["error"]),
            ("跳过", counts["skipped"]), ("行覆盖率", coverage),
        ]
    )
    case_rows = []
    for case in cases:
        detail = ""
        if case.details:
            detail = "<details><summary>查看详情</summary><pre>" + escape(
                "\n\n".join(case.details)
            ) + "</pre></details>"
        case_rows.append(
            f'<tr data-result="{case.status}"><td>{escape(case.name)}'
            f'<small>{escape(case.suite)}</small>{detail}</td>'
            f'<td><span class="chip {case.status}">{LABELS[case.status]}</span></td>'
            f'<td>{case.seconds:.3f} s</td></tr>'
        )
    cover_rows = []
    for filename, hit, total in files:
        line_rate = 100 * hit / total if total else 0
        meter = f'<meter min="0" max="100" value="{line_rate:.1f}"></meter>' if total else "—"
        cover_rows.append(f"<tr><td>{escape(filename)}</td><td>{hit} / {total}</td><td>{meter}</td></tr>")
    options = "".join(f'<option value="{key}">{label}</option>' for key, label in LABELS.items())
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>WanAndroid Quality Lab · 接口质量报告</title>
<style>
:root {{ color-scheme:light; --ink:#182841; --muted:#465870; --line:#dae3ee; --blue:#185693; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font:16px/1.55 system-ui,sans-serif; color:var(--ink); background:#edf3fa; }}
main {{ max-width:1040px; margin:auto; padding:32px 16px; }}
header {{ background:#142c49; color:white; border-radius:18px; padding:28px; }}
header p {{ color:#d9e6f5; }}
h1,h2,p {{ margin:0 0 .7em; }}
h1 {{ font-size:clamp(1.7rem,5vw,2.8rem); margin-bottom:.25em; }}
.kicker {{ letter-spacing:.15em; font-size:.82rem; font-weight:700; }}
.cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:12px; margin:16px 0; }}
.card,section {{ background:white; border:1px solid var(--line); border-radius:14px; padding:16px; }}
.card span,small {{ display:block; color:var(--muted); overflow-wrap:anywhere; }}
.card strong {{ display:block; font-size:1.75rem; }}
section {{ margin-top:16px; }}
.scroll {{ overflow:auto; }}
table {{ width:100%; border-collapse:collapse; text-align:left; }}
th,td {{ border-bottom:1px solid var(--line); padding:10px; vertical-align:top; }}
td:first-child {{ overflow-wrap:anywhere; }}
td:nth-child(2),td:nth-child(3) {{ white-space:nowrap; }}
tr[hidden] {{ display:none; }}
.chip {{ display:inline-block; border-radius:999px; padding:3px 10px; font-weight:650; font-size:.84rem; }}
.good,.passed {{ background:#d2f3e4; color:#095339; }}
.bad,.failure,.error {{ background:#ffe0e3; color:#8e1b29; }}
.skipped {{ background:#faefcb; color:#674d07; }}
select {{ padding:5px 9px; font:inherit; }}
summary {{ cursor:pointer; color:var(--blue); }}
pre {{ white-space:pre-wrap; overflow-wrap:anywhere; font-size:.82rem; }}
footer {{ margin-top:16px; color:var(--muted); }}
</style>
</head><body><main>
<header>
<p class="kicker">WANANDROID QUALITY LAB</p>
<h1>玩 Android 接口质量报告</h1>
<p>本机接口替身 · JUnit 执行结果 · Python 行覆盖率</p>
<span class="chip {state}">质量门禁：{gate}</span>
</header>
<div class="cards">{cards}</div>
<section><h2>场景明细</h2>
<p><label for="filter">按结果筛选：</label><select id="filter"><option value="all">全部</option>{options}</select>
<span id="visible" aria-live="polite">显示 {len(cases)} 个用例</span></p>
<div class="scroll"><table><thead><tr><th scope="col">用例</th><th scope="col">结果</th><th scope="col">耗时</th></tr></thead>
<tbody id="cases">{''.join(case_rows)}</tbody></table></div></section>
<section><h2>覆盖率明细</h2>
<p>执行 {covered} / {lines} 行。本次门槛 {threshold}%，仅统计指定模块，不代表需求覆盖率。</p>
<div class="scroll"><table><thead><tr><th scope="col">模块</th><th scope="col">覆盖行 / 总行</th><th scope="col">覆盖条</th></tr></thead>
<tbody>{''.join(cover_rows)}</tbody></table></div></section>
<footer>pytest 退出码：{exit_code}。本报告不是线上服务可用性证明；失败详情只保留诊断摘要。</footer>
</main>
<script>
const filter = document.getElementById("filter");
filter.addEventListener("change", () => {{
  let count = 0;
  for (const row of document.querySelectorAll("#cases tr")) {{
    row.hidden = filter.value !== "all" && row.dataset.result !== filter.value;
    if (!row.hidden) count++;
  }}
  document.getElementById("visible").textContent = "显示 " + count + " 个用例";
}});
</script>
</body></html>
"""


def write_report(junit, coverage, target, exit_code, threshold=90):
    # 失败中止时也可生成报告；明确标记缺失输入和非零退出。
    cases = read_cases(junit) if junit.is_file() else []
    files = read_coverage(coverage) if coverage.is_file() else []
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".tmp")
    temporary.write_text(render(cases, files, exit_code, threshold), encoding="utf-8")
    temporary.replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junit", type=Path, required=True)
    parser.add_argument("--coverage", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exit-code", type=int, required=True)
    args = parser.parse_args()
    write_report(args.junit, args.coverage, args.out, args.exit_code)


if __name__ == "__main__":
    main()
