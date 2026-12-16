"""按本次执行的完整标识清理；编辑前后的两个状态都能识别。"""
from common.http_client import expect_code


def find_owned(items, name, link):
    matches = [item for item in items if item["name"] == name and item["link"] == link]
    if len(matches) > 1:
        raise AssertionError("发现多个匹配条目；不执行清理")
    if not matches:
        return None
    entry_id = matches[0]["id"]
    if type(entry_id) is not int:
        raise AssertionError("收藏 ID 不是整数；不执行清理")
    return entry_id


def cleanup_collection(api, name, link, *, updated=None, expected_id=None):
    items = expect_code(api.list_all())
    variants = [(name, link)] if updated is None else [(name, link), updated]
    matches = {entry_id for pair in variants if (entry_id := find_owned(items, *pair)) is not None}
    if len(matches) > 1 or (matches and expected_id is not None and matches != {expected_id}):
        raise AssertionError("收藏归属与登记 ID 不一致；不执行清理")
    if matches:
        expect_code(api.delete(matches.pop()))
