"""登录模块接口"""


class LoginApi:

    def __init__(self, client):
        self.client = client

    def login(self, username, password):
        """登录接口，成功后 cookie 保存在 client.session 中"""
        return self.client.post(
            "/user/login",
            data={"username": username, "password": password},
        )
