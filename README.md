# 玩 Android API 自动化测试

一套可离线复现、可选真实联调的接口自动化验收系统。使用 **pytest + requests + Allure** 验证登录、用户信息、收藏三个业务模块。默认运行不会访问玩 Android 或使用真实账号；安装完依赖后，断网也能演示。

## 三分钟复现

需要 Python 3.10 或更高版本。先创建虚拟环境：

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell（与上一行二选一）
# .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/run_demo.py
```

若 PowerShell 禁止激活脚本，可用 `.\.venv\Scripts\python.exe` 替代上述后两条命令里的 `python`。安装依赖需要网络或本地包缓存。

| 证据 | 位置 |
| --- | --- |
| 可直接打开的质量仪表盘 | `report/quality.html` |
| 测试数量、失败位置、覆盖率 | 终端 |
| JUnit 测试结果 | `report/junit.xml` |
| 代码覆盖结果 | `report/coverage.xml` |
| Allure 原始结果 | `report/allure-results/` |

双击 `report/quality.html` 即可筛选测试结果、展开失败详情并查看各模块覆盖率。不需要 Java、Web 服务器或外部资源。

安装 Allure CLI 后可运行 `allure serve report/allure-results` 查看交互报告。没有 Allure CLI 不影响运行和生成证据。只想演示登录时，运行 `python -m pytest -m smoke -q`。

## 项目设计

- **接口层 `api/`**：集中维护接口路径和请求参数。
- **公共层 `common/`**：统一处理超时、HTTP 状态、JSON/业务协议与配置；日志和报告不记录请求参数、响应正文或 Cookie。
- **用例与数据 `test_case/`、`data/`**：登录进行 YAML 参数化；收藏验证新增、查询、编辑、删除的全生命周期；按 ID 检查持久化，失败时按编辑前后的唯一标识清理。
- **离线替身 `tests_support/`**：在本机随机端口处理真实 HTTP 请求；演示 Cookie 和收藏状态，不假装覆盖线上所有行为。
- **CI `.github/workflows/ci.yml`**：GitHub Actions 在 Python 3.10 和 3.12 上运行同一个演示入口，上传证据。可在 [Actions](https://github.com/JungleFishs/wanandroid-api-test/actions) 打开某次运行并从 Artifacts 下载报告。90% 门槛仅针对 `api/`、`common/` 及报告生成器的行覆盖率。

## 故障演示：证明测试不是只会亮绿灯

```bash
python scripts/run_demo.py --fault stale-delete
```

仅离线替身会让一次删除返回“成功”而保留记录。测试会复查持久化状态并失败（退出码 1）；打开 `report/fault-stale-delete/quality.html` 可看到失败位置和诊断。故障报告不会覆盖正常报告。CI 同时检查默认验收和这一预期失败。

## 可选：真实服务联调

使用 [玩 Android 开放 API](https://www.wanandroid.com/blog/show/2) 和你自己专用的测试账号。通过系统或终端安全地设置 `WANANDROID_USERNAME`、`WANANDROID_PASSWORD`，不要把账号密码提交到仓库。然后运行：

```bash
python -m pytest -m integration --live -q
```

真实模式会用该账号新增并清理本次测试的收藏。外部服务超时可能导致清理也失败；出现 teardown 错误时请登录核对 `api-test-` 前缀条目。CI 不运行真实模式。

完整用例矩阵、设计取舍和演示顺序见 [答辩与测试说明](docs/defense.md)。
