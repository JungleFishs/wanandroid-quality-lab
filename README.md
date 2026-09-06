# wanandroid-api-test

基于 **pytest + requests + allure** 的接口自动化测试项目，测试对象为公开的练手平台 [玩 Android](https://www.wanandroid.com)，覆盖登录、用户信息、收藏三个业务模块。

## 项目结构

```
wanandroid-api-test
├── config/
│   └── config.yaml          # 全局配置：域名、测试账号
├── common/
│   ├── config_loader.py     # 读取配置和 yaml 测试数据
│   └── http_client.py       # requests 封装：统一域名、日志、Allure 步骤
├── api/                     # 接口层：按业务模块封装接口
│   ├── login_api.py
│   ├── user_api.py
│   └── collect_api.py
├── data/
│   └── login_data.yaml      # 登录模块的参数化用例数据
├── test_case/               # 测试用例
│   ├── test_login.py        # 登录（数据驱动，含正向/反向场景）
│   ├── test_user_info.py    # 用户信息（依赖登录态）
│   └── test_collect.py      # 收藏（新增->查询->删除业务流程）
├── conftest.py              # 全局 fixture：登录一次，全用例共享 cookie
├── pytest.ini
└── requirements.txt
```

## 分层说明

- **用例层**（test_case）：只写测试逻辑和断言，不出现 URL 和请求细节；
- **接口层**（api）：每个业务模块一个类，一个接口一个方法，改接口路径只改这里；
- **公共层**（common）：请求封装、配置读取；
- **数据层**（data / config）：用例数据和账号配置与代码分离。

## 环境准备

```bash
# 1. Python 3.9+，创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/

# 3. 安装 Allure 命令行（需要 Java 8+），有 npm 时最简单
npm install -g allure-commandline
```

测试账号需在 [wanandroid.com](https://www.wanandroid.com) 自行注册，然后修改 `config/config.yaml` 中的 `account`。

## 运行

```bash
# 跑全部用例并输出 Allure 数据
python -m pytest --alluredir=./report/tmp --clean-alluredir

# 打开报告
allure serve ./report/tmp

# 只跑冒烟用例
python -m pytest -m smoke --alluredir=./report/tmp --clean-alluredir
```

## 已实现

- 统一请求封装（域名拼接、超时、日志）
- 登录态管理：session 级 fixture 登录一次，cookie 全程复用
- yaml 数据驱动的参数化用例
- 业务流程串联用例（新增收藏 -> 查询列表 -> 删除）
- Allure 报告（epic/feature 分层、请求响应附件）
- 日志落盘（logs/test.log）

## 计划中

- 接入 GitHub Actions 持续集成
- pytest-xdist 并发执行
- 失败用例自动重跑
