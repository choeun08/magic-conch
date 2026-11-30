import json
import os
import sys

# 저장 폴더 위치: exe로 실행하면 exe 옆, 아니면 이 파일 옆의 data 폴더
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


def load_json(name, default):
    """data 폴더에서 파일을 읽는다. 없으면 default를 돌려준다."""
    path = os.path.join(DATA_DIR, name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(name, data):
    """data 폴더에 파일로 저장한다. (한글 그대로 저장)"""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(os.path.join(DATA_DIR, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)