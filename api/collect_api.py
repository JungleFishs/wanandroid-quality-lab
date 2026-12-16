"""收藏模块接口。"""


class CollectApi:
    def __init__(self, client):
        self.client = client

    def add(self, name, link):
        return self.client.post(
            "/lg/collect/addtool/json", data={"name": name, "link": link},
        )

    def list_all(self):
        return self.client.get("/lg/collect/usertools/json")

    def update(self, collect_id, name, link):
        return self.client.post(
            "/lg/collect/updatetool/json",
            data={"id": collect_id, "name": name, "link": link},
        )

    def delete(self, collect_id):
        return self.client.post(
            "/lg/collect/deletetool/json", data={"id": collect_id},
        )
