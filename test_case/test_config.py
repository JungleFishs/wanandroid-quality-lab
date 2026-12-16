import pytest

from common.config_loader import LIVE_URL, live_settings


@pytest.mark.parametrize("missing", ["WANANDROID_USERNAME", "WANANDROID_PASSWORD"])
def test_live_requires_both_environment_variables(monkeypatch, missing):
    monkeypatch.setenv("WANANDROID_USERNAME", "sample-test-account")
    monkeypatch.setenv("WANANDROID_PASSWORD", "not-a-real-password")
    monkeypatch.delenv(missing)
    with pytest.raises(ValueError, match=missing):
        live_settings()


def test_live_settings_do_not_display_credentials(monkeypatch):
    monkeypatch.setenv("WANANDROID_USERNAME", "sample-test-account")
    monkeypatch.setenv("WANANDROID_PASSWORD", "not-a-real-password")
    settings = live_settings()
    assert settings.host == LIVE_URL
    assert settings.username == "sample-test-account"
    assert settings.password == "not-a-real-password"
    assert settings.username not in repr(settings)
    assert settings.password not in repr(settings)
