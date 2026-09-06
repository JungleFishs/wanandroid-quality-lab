"""读取配置文件和测试数据文件的小工具"""
from pathlib import Path

import yaml

# 项目根目录：common/ 的上一级
BASE_DIR = Path(__file__).resolve().parent.parent


def load_yaml(relative_path):
    """按项目根目录的相对路径读取 yaml 文件"""
    with open(BASE_DIR / relative_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_config():
    """读取全局配置 config/config.yaml"""
    return load_yaml("config/config.yaml")
