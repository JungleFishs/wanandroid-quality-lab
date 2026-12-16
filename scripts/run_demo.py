"""统一的离线测试入口；即使用例失败也生成报告，并保留 pytest 的退出状态。"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

from quality_report import write_report

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "report"
MIN_COVERAGE = 90


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fault", choices=["stale-delete"], help="演示一次实际会被抓到的故障")
    args = parser.parse_args()
    output = REPORT / f"fault-{args.fault}" if args.fault else REPORT
    junit = output / "junit.xml"
    coverage = output / "coverage.xml"
    dashboard = output / "quality.html"
    pytest_options = ["--demo-fault", args.fault] if args.fault else []
    for target in (junit, coverage, dashboard):
        target.unlink(missing_ok=True)
    env = os.environ.copy()
    env.pop("PYTEST_ADDOPTS", None)  # 离线入口不接受环境注入的 --live。
    code = subprocess.call(
        [
            sys.executable, "-m", "pytest", "-q",
            "--cov=api", "--cov=common", "--cov=scripts.quality_report",
            "--cov-report=term-missing", f"--cov-report=xml:{coverage}",
            f"--cov-fail-under={MIN_COVERAGE}",
            f"--junitxml={junit}",
            f"--alluredir={output / 'allure-results'}", "--clean-alluredir",
            *pytest_options,
        ],
        cwd=ROOT,
        env=env,
    )
    try:
        write_report(junit, coverage, dashboard, code, MIN_COVERAGE)
    except (OSError, ValueError, SyntaxError, KeyError) as exc:
        print(f"无法生成质量报告：{exc}", file=sys.stderr)
        return code or 1
    print(f"离线质量报告：{dashboard}")
    return code


if __name__ == "__main__":
    sys.exit(main())
