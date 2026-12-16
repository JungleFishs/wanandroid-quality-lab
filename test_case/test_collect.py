from uuid import uuid4

import allure
import pytest

from api.collect_api import CollectApi
from common.http_client import HttpClient, expect_code
from tests_support.collection_cleanup import cleanup_collection, find_owned


@allure.feature("收藏")
@pytest.mark.integration
def test_add_query_delete_flow(collect_api, request):
    token = uuid4().hex
    name = f"api-test-{token}"
    link = f"https://example.com/{token}"
    verified_deleted = False

    def cleanup():
        if not verified_deleted:
            cleanup_collection(collect_api, name, link)

    request.addfinalizer(cleanup)

    with allure.step("新增本次测试专用收藏"):
        data = expect_code(collect_api.add(name, link))
        created_id = data.get("id") if isinstance(data, dict) else None

    with allure.step("按唯一名称与链接定位，并按 ID 校验"):
        listed_id = find_owned(expect_code(collect_api.list_all()), name, link)
        assert listed_id is not None, "未找到本次新增条目"
        if created_id is not None:
            assert type(created_id) is int
            assert created_id == listed_id

    with allure.step("删除后确认该 ID 不再出现"):
        expect_code(collect_api.delete(listed_id))
        remaining = expect_code(collect_api.list_all())
        assert all(item["id"] != listed_id for item in remaining)
        verified_deleted = True


@allure.feature("收藏")
@pytest.mark.integration
def test_anonymous_cannot_list_collections(settings):
    with HttpClient(settings.host) as client:
        expect_code(CollectApi(client).list_all(), -1001)
