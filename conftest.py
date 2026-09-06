"""pytest 全局 fixtures：所有用例共用的 HTTP 客户端和接口对象"""
import sys
from pathlib import Path

import pytest

# 保证 pytest 在任意目录执行时都能找到项目内的模块
sys.path.insert(0, str(Path(__file__).parent))

from api.collect_api import CollectApi
from api.login_api import LoginApi
from api.user_api import UserApi
from common.config_loader import load_config
from common.http_client import HttpClient


@pytest.fixture(scope="session")
def config():
    """全局配置（域名、测试账号等）"""
    return load_config()


@pytest.fixture(scope="session")
def client(config):
    """全局 HTTP 客户端：整个测试会话先登录一次，后续请求自动携带 cookie"""
    c = HttpClient(config["host"])
    LoginApi(c).login(config["account"]["username"], config["account"]["password"])
    return c


@pytest.fixture(scope="session")
def user_api(client):
    return UserApi(client)


@pytest.fixture(scope="session")
def collect_api(client):
    return CollectApi(client)
