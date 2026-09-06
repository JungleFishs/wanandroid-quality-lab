"""登录模块测试用例（数据驱动：用例数据来自 data/login_data.yaml）"""
import allure
import pytest

from api.login_api import LoginApi
from common.config_loader import load_config, load_yaml
from common.http_client import HttpClient

login_cases = load_yaml("data/login_data.yaml")
config = load_config()


@allure.epic("玩Android接口自动化测试")
@allure.feature("登录模块")
@pytest.mark.smoke
class TestLogin:

    @pytest.mark.parametrize("case", login_cases, ids=[c["case_name"] for c in login_cases])
    def test_login(self, case):
        """逐条执行 yaml 里的登录场景，正向用例额外校验返回的用户名"""
        # 登录接口本身不需要登录态，所以这里新建一个独立的客户端
        resp = LoginApi(HttpClient(config["host"])).login(
            case["username"], case["password"]
        )
        assert resp["errorCode"] == case["expect_error_code"], resp
        if case["expect_error_code"] == 0:
            assert resp["data"]["username"] == case["username"]
