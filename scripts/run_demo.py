"""生成可供答辩核对的离线测试证据；保留 pytest 的退出状态。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    return subprocess.call(
        [
            sys.executable, "-m", "pytest", "-q",
            "--cov=api", "--cov=common", "--cov-report=term-missing",
            "--cov-report=xml:report/coverage.xml", "--cov-fail-under=90",
            "--junitxml=report/junit.xml",
            "--alluredir=report/allure-results", "--clean-alluredir",
        ],
        cwd=ROOT,
    )


if __name__ == "__main__":
    sys.exit(main())
