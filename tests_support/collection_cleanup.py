"""根据本次测试的唯一标识清理，不误删已有收藏。"""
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


def cleanup_collection(api, name, link):
    entry_id = find_owned(expect_code(api.list_all()), name, link)
    if entry_id is not None:
        expect_code(api.delete(entry_id))
