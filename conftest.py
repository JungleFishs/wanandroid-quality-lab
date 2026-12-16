"""默认启动回环地址测试服务；只有 --live 才访问公网。"""
import pytest

from api.collect_api import CollectApi
from api.login_api import LoginApi
from api.user_api import UserApi
from common.config_loader import Settings, live_settings
from common.http_client import HttpClient, expect_code
from tests_support.demo_server import DEMO_PASSWORD, DEMO_USERNAME, demo_server


def pytest_addoption(parser):
    parser.addoption("--live", action="store_true", help="对玩 Android 真实服务联调")


def pytest_configure(config):
    if config.getoption("--live"):
        try:
            live_settings()
        except ValueError as exc:
            raise pytest.UsageError(str(exc)) from None


@pytest.fixture(scope="session")
def settings(pytestconfig):
    if pytestconfig.getoption("--live"):
        yield live_settings()
    else:
        with demo_server() as url:
            yield Settings(url, DEMO_USERNAME, DEMO_PASSWORD)


@pytest.fixture(scope="session")
def client(settings):
    with HttpClient(settings.host) as http:
        expect_code(LoginApi(http).login(settings.username, settings.password))
        yield http


@pytest.fixture
def user_api(client):
    return UserApi(client)


@pytest.fixture
def collect_api(client):
    return CollectApi(client)
