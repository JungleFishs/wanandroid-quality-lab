"""收藏模块接口"""


class CollectApi:

    def __init__(self, client):
        self.client = client

    def add(self, name, link):
        """新增收藏网址（需要登录态）"""
        return self.client.post(
            "/lg/collect/addtool/json",
            data={"name": name, "link": link},
        )

    def list_all(self):
        """查询收藏网址列表（需要登录态）"""
        return self.client.get("/lg/collect/usertools/json")

    def delete(self, collect_id):
        """删除收藏网址（需要登录态）"""
        return self.client.post(
            "/lg/collect/deletetool/json",
            data={"id": collect_id},
        )
