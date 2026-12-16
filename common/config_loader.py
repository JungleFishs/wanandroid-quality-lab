"""加载项目内的 YAML；真实账号只从环境变量读取。"""
import os
from dataclasses import dataclass
from pathlib import Path

import yaml

BASE_DIR = Path(__file__).resolve().parent.parent
LIVE_URL = "https://www.wanandroid.com"


def load_yaml(relative_path):
    with (BASE_DIR / relative_path).open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


@dataclass(frozen=True, repr=False)
class Settings:
    host: str
    username: str
    password: str


def live_settings():
    username = os.environ.get("WANANDROID_USERNAME", "")
    password = os.environ.get("WANANDROID_PASSWORD", "")
    if not username.strip() or not password:
        raise ValueError("--live 需要 WANANDROID_USERNAME 和 WANANDROID_PASSWORD")
    return Settings(LIVE_URL, username, password)
