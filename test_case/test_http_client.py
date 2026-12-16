from unittest.mock import Mock

import pytest
import requests

from common.http_client import ApiProtocolError, HttpClient, expect_code


@pytest.mark.parametrize(
    "status, raw, message",
    [
        (302, "", "HTTP 302"),
        (503, "private-response-body", "HTTP 503"),
        (200, "private-response-body", "非 JSON"),
        (200, '{"errorCode": false, "data": null}', "响应结构"),
        (200, '{"errorCode": 0}', "响应结构"),
    ],
)
def test_http_errors_contain_no_response_body(status, raw, message, monkeypatch):
    response = requests.Response()
    response.status_code = status
    response.encoding = "utf-8"
    response._content = raw.encode()
    with HttpClient("http://127.0.0.1:1") as client:
        request = Mock(return_value=response)
        monkeypatch.setattr(client.session, "request", request)
        with pytest.raises(ApiProtocolError, match=message) as error:
            client.get("/demo")
        assert "private-response-body" not in str(error.value)
        request.assert_called_once_with(
            "GET", "http://127.0.0.1:1/demo", timeout=(3, 10), allow_redirects=False,
        )


def test_timeout_does_not_log_credentials(monkeypatch, caplog):
    password = "fake-private-value"
    with HttpClient("http://127.0.0.1:1") as client:
        monkeypatch.setattr(client.session, "request", Mock(side_effect=requests.Timeout(password)))
        with pytest.raises(ApiProtocolError, match="Timeout") as error:
            client.post("/user/login", data={"password": password})
    assert password not in str(error.value)
    assert password not in caplog.text


def test_business_assertion_does_not_expose_payload():
    with pytest.raises(AssertionError, match="期望 0，实际 -1") as error:
        expect_code({"errorCode": -1, "data": {"password": "fake-private-value"}})
    assert "fake-private-value" not in str(error.value)
