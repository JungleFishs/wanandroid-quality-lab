"""收藏模块测试用例：走一遍 新增 -> 查询 -> 删除 的完整业务流程"""
import time

import allure


@allure.epic("玩Android接口自动化测试")
@allure.feature("收藏模块")
class TestCollect:

    def test_add_query_delete_flow(self, collect_api, config):
        """新增收藏后能在列表中查到，删除接口返回成功"""
        # 名称带时间戳，避免和已有的收藏重名
        name = f"自动化测试-{int(time.time())}"
        link = config["collect_link"]

        with allure.step("1. 新增收藏"):
            add_resp = collect_api.add(name, link)
            assert add_resp["errorCode"] == 0, add_resp
            collect_id = add_resp["data"]["id"]

        with allure.step("2. 查询收藏列表，确认刚收藏的网址存在"):
            list_resp = collect_api.list_all()
            assert list_resp["errorCode"] == 0, list_resp
            links = [tool["link"] for tool in list_resp["data"]]
            assert link in links

        with allure.step("3. 删除收藏，确认删除成功"):
            del_resp = collect_api.delete(collect_id)
            assert del_resp["errorCode"] == 0, del_resp
