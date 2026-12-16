import pytest

from scripts import quality_report as report


def xml(tmp_path, filename, content):
    path = tmp_path / filename
    path.write_text(content, encoding="utf-8")
    return path


def test_report_deduplicates_teardown_and_escapes_details(tmp_path):
    junit = xml(tmp_path, "junit.xml", """
        <testsuites><testsuite>
          <testcase classname="suite" name="repeated" time="0.2"><failure message="failed"/></testcase>
          <testcase classname="suite" name="repeated" time="0.1"><error>&lt;em&gt;details&lt;/em&gt;</error></testcase>
          <testcase classname="suite" name="rest" time="0.1"><skipped message="skip"/></testcase>
        </testsuite></testsuites>""")
    cases = report.read_cases(junit)
    assert len(cases) == 2
    assert cases[0].status == "error"
    assert cases[0].seconds == pytest.approx(0.3)
    assert len(cases[0].details) == 2
    html = report.render(cases, [("<core>", 9, 10)], 1)
    assert "质量门禁：未通过" in html
    assert "&lt;em&gt;details&lt;/em&gt;" in html
    assert "&lt;core&gt;" in html
    assert 'data-result="skipped"' in html


def test_report_calculates_weighted_coverage_and_writes_html(tmp_path):
    junit = xml(tmp_path, "junit.xml", '<testsuite><testcase name="ok"/></testsuite>')
    coverage = xml(tmp_path, "coverage.xml", """
        <coverage><packages><package><classes><class filename="core.py">
          <lines><line hits="3"/><line hits="0"/><line hits="1"/></lines>
        </class><class filename="other.py"><lines><line hits="0"/></lines></class>
        </classes></package></packages></coverage>""")
    assert report.read_coverage(coverage) == [("core.py", 2, 3), ("other.py", 0, 1)]
    target = tmp_path / "nested" / "report.html"
    report.write_report(junit, coverage, target, 0, threshold=50)
    html = target.read_text(encoding="utf-8")
    assert "50.0%" in html
    assert "质量门禁：通过" in html
    assert "质量门禁：未通过" in report.render(
        report.read_cases(junit), report.read_coverage(coverage), 0, threshold=51
    )
    assert not target.with_suffix(".tmp").exists()


def test_missing_results_do_not_show_a_pass(tmp_path):
    absent = tmp_path / "absent.xml"
    out = tmp_path / "report.html"
    report.write_report(absent, absent, out, 4)
    html = out.read_text(encoding="utf-8")
    assert "质量门禁：未通过" in html
    assert "无数据" in html


@pytest.mark.parametrize("time", ["NaN", "inf", "-1"])
def test_rejects_invalid_durations(tmp_path, time):
    junit = xml(tmp_path, "junit.xml", f'<testsuite><testcase name="bad" time="{time}"/></testsuite>')
    with pytest.raises(ValueError, match="时长"):
        report.read_cases(junit)


def test_rejects_wrong_xml_formats(tmp_path):
    bad = xml(tmp_path, "bad.xml", "<unexpected/>")
    with pytest.raises(ValueError, match="JUnit"):
        report.read_cases(bad)
    with pytest.raises(ValueError, match="覆盖率"):
        report.read_coverage(bad)


def test_cli_generates_a_report_for_missing_inputs(tmp_path, monkeypatch):
    target = tmp_path / "quality.html"
    missing = str(tmp_path / "missing.xml")
    monkeypatch.setattr("sys.argv", ["quality_report", "--junit", missing, "--coverage",
                                   missing, "--out", str(target), "--exit-code", "2"])
    report.main()
    assert "pytest 退出码：2" in target.read_text(encoding="utf-8")
