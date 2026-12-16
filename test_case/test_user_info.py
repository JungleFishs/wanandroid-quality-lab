import allure
import pytest

from api.user_api import UserApi
from common.http_client import HttpClient, expect_code


@allure.feature("用户信息")
@pytest.mark.integration
def test_get_user_info(user_api, settings):
    data = expect_code(user_api.get_user_info())
    if data["userInfo"]["username"] != settings.username:
        pytest.fail("用户信息与登录账号不一致", pytrace=False)


@allure.feature("用户信息")
@pytest.mark.integration
def test_anonymous_cannot_read_user(settings):
    with HttpClient(settings.host) as client:
        expect_code(UserApi(client).get_user_info(), -1001)
