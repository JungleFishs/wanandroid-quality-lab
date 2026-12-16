from uuid import uuid4

import allure
import pytest

from api.login_api import LoginApi
from common.config_loader import load_yaml
from common.http_client import HttpClient, expect_code

CASES = load_yaml("data/login_data.yaml")


@allure.feature("登录")
@pytest.mark.smoke
@pytest.mark.integration
@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_login(settings, case):
    passwords = {"valid": settings.password, "incorrect": uuid4().hex, "empty": ""}
    with HttpClient(settings.host) as client:
        response = LoginApi(client).login(settings.username, passwords[case["password_kind"]])
        data = expect_code(response, case["expected_code"])
        if case["password_kind"] == "valid":
            if not isinstance(data, dict) or data.get("username") != settings.username:
                pytest.fail("登录返回的用户名与本次账号不一致", pytrace=False)
