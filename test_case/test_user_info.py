"""用户信息模块测试用例"""
import allure

from common.config_loader import load_config


@allure.epic("玩Android接口自动化测试")
@allure.feature("用户信息模块")
class TestUserInfo:

    def test_get_user_info(self, user_api, config):
        """登录后获取个人信息，校验返回的就是当前登录账号"""
        resp = user_api.get_user_info()
        assert resp["errorCode"] == 0, resp
        assert resp["data"]["userInfo"]["username"] == config["account"]["username"]
