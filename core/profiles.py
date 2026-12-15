import json
import re
from pathlib import Path


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def index_by_id(rows: list) -> dict:
    if not isinstance(rows, list):
        raise ValueError("목록이 필요합니다.")
    index = {}
    for row in rows:
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in index:
            raise ValueError(f"빈 ID 또는 중복 ID: {key}")
        index[key] = row
    return index


def load_profile(path: Path) -> dict:
    # Profiles use the JSON-compatible subset of YAML 1.2.
    profile = read_json(path)
    if profile["id"] != path.parent.name or not re.fullmatch(r"[a-z0-9_-]+", profile["id"]):
        raise ValueError("프로젝트 ID와 폴더 이름을 확인하세요.")
    if type(profile["new_hours"]) is not int or profile["new_hours"] <= 0:
        raise ValueError("신규 시간은 양의 정수여야 합니다.")
    if not profile["name"].strip() or not profile["display_name"].strip():
        raise ValueError("프로젝트 이름이 필요합니다.")
    if not index_by_id(profile["categories"]):
        raise ValueError("최소 한 개의 분야가 필요합니다.")
    for category in profile["categories"]:
        if not category["name"].strip() or not re.fullmatch(r"#[0-9a-fA-F]{6}", category["color"]):
            raise ValueError("분야 이름 또는 색상을 확인하세요.")
    return profile
