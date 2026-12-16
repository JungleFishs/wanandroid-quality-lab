"""HTTP 传输和响应协议；日志、报告只记录安全的请求元数据。"""
import logging

import allure
import requests

logger = logging.getLogger(__name__)


class ApiProtocolError(RuntimeError):
    """HTTP、网络或响应结构异常（不包含请求参数和响应正文）。"""


def expect_code(response, expected=0):
    code = response["errorCode"]
    if code != expected:
        raise AssertionError(f"业务码不符：期望 {expected}，实际 {code}")
    return response["data"]


class HttpClient:
    def __init__(self, base_url, timeout=(3, 10)):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        if self.base_url.startswith("http://127.0.0.1:"):
            self.session.trust_env = False

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.session.close()

    def request(self, method, path, **kwargs):
        with allure.step(f"{method} {path}"):
            try:
                response = self.session.request(
                    method, self.base_url + path, timeout=self.timeout,
                    allow_redirects=False, **kwargs,
                )
            except requests.RequestException as exc:
                raise ApiProtocolError(
                    f"{method} {path}: {type(exc).__name__}"
                ) from None
            status = response.status_code
            logger.info("%s %s -> %s", method, path, status)
            allure.attach(str(status), "HTTP 状态", allure.attachment_type.TEXT)
            if not 200 <= status < 300:
                raise ApiProtocolError(f"{method} {path}: HTTP {status}")
            try:
                payload = response.json()
            except ValueError:
                raise ApiProtocolError(f"{method} {path}: 非 JSON 响应") from None
            if (
                not isinstance(payload, dict)
                or type(payload.get("errorCode")) is not int
                or "data" not in payload
            ):
                raise ApiProtocolError(f"{method} {path}: 响应结构不符合约定")
            return payload

    def get(self, path, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path, **kwargs):
        return self.request("POST", path, **kwargs)
