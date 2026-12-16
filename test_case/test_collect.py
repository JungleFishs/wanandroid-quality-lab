from uuid import uuid4

import allure
import pytest

from api.collect_api import CollectApi
from common.http_client import HttpClient, expect_code
from tests_support.collection_cleanup import cleanup_collection, find_owned


@allure.feature("收藏")
@pytest.mark.integration
def test_collection_lifecycle(collect_api, request):
    token = uuid4().hex
    initial = (f"api-test-{token}", f"https://example.com/{token}")
    updated = (f"api-test-{token}-updated", f"https://example.com/{token}/updated")
    listed_id = None
    verified_deleted = False

    def cleanup():
        if not verified_deleted:
            cleanup_collection(collect_api, *initial, updated=updated, expected_id=listed_id)

    request.addfinalizer(cleanup)

    with allure.step("新增并核对收藏 ID"):
        data = expect_code(collect_api.add(*initial))
        created_id = data.get("id") if isinstance(data, dict) else None
        listed_id = find_owned(expect_code(collect_api.list_all()), *initial)
        assert listed_id is not None, "未找到本次新增条目"
        if created_id is not None:
            assert type(created_id) is int and created_id == listed_id

    with allure.step("编辑后校验原 ID 不变、旧名称与链接不再存在"):
        expect_code(collect_api.update(listed_id, *updated))
        items = expect_code(collect_api.list_all())
        assert find_owned(items, *updated) == listed_id, "编辑成功但新状态未持久化"
        assert find_owned(items, *initial) is None, "编辑后仍存在旧状态"

    with allure.step("删除后确认该 ID 不再出现"):
        expect_code(collect_api.delete(listed_id))
        remaining = expect_code(collect_api.list_all())
        assert all(item["id"] != listed_id for item in remaining), "删除成功但 ID 仍存在"
        verified_deleted = True


@allure.feature("收藏")
@pytest.mark.integration
def test_anonymous_cannot_list_collections(settings):
    with HttpClient(settings.host) as client:
        expect_code(CollectApi(client).list_all(), -1001)
