"""用户信息模块接口"""


class UserApi:

    def __init__(self, client):
        self.client = client

    def get_user_info(self):
        """获取当前登录用户的个人信息（需要登录态）"""
        return self.client.get("/user/lg/userinfo/json")
