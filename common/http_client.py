"""对 requests 做一层简单封装：统一拼接域名、打印日志、记录到 Allure 报告"""
import logging

import allure
import requests

from common.config_loader import BASE_DIR

# 日志同时输出到控制台和 logs/test.log
log_dir = BASE_DIR / "logs"
log_dir.mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(log_dir / "test.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("api-test")


class HttpClient:
    """基于 requests.Session 的 HTTP 客户端，登录后 cookie 会自动保持"""

    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def request(self, method, path, **kwargs):
        url = self.base_url + path
        params = kwargs.get("data") or kwargs.get("params") or {}
        logger.info(">>> %s %s  参数: %s", method, url, params)

        resp = self.session.request(method, url, timeout=10, **kwargs)
        logger.info("<<< %s %s", resp.status_code, resp.text[:200])

        # 每次请求在 Allure 报告中展开为一个步骤，附带请求和响应内容
        with allure.step(f"{method} {path}"):
            allure.attach(str(params), "请求参数", allure.attachment_type.TEXT)
            allure.attach(resp.text, "响应内容", allure.attachment_type.TEXT)
        return resp.json()

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)
