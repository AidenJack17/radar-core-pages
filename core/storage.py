import json
from datetime import date, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit

from .analysis import Result, Status
from .profiles import index_by_id, read_json

COVERAGE = {"full", "partial", "summary", "title", "metadata"}


def write_json(path: Path, data) -> None:
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    if path.exists() and path.read_bytes() == payload:
        return
    handle = NamedTemporaryFile(dir=path.parent, delete=False)
    temporary_path = Path(handle.name)
    try:
        with handle:
            handle.write(payload)
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def timestamp(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError(f"시간대가 필요합니다: {value}")
    return parsed


def load_records(directory: Path, profile: dict) -> tuple[list, list]:
    sources = read_json(directory / "sources.json")
    analyses = read_json(directory / "analyses.json")
    categories = index_by_id(profile["categories"])
    records = index_by_id(sources)
    index_by_id(analyses)
    for row in sources:
        if row["category"] not in categories or row["coverage"] not in COVERAGE:
            raise ValueError(f"분야 또는 확보 범위 오류: {row['id']}")
        if type(row["is_test"]) is not bool or not row["source"].strip() or not row["title"].strip():
            raise ValueError(f"출처, 제목 또는 테스트 여부 오류: {row['id']}")
        if not isinstance(row["content"], str):
            raise ValueError("content는 문자열이어야 합니다.")
        department = row.get("department")
        if department is not None and (not isinstance(department, str) or not department.strip()):
            raise ValueError(f"담당부서는 비어 있지 않은 문자열이어야 합니다: {row['id']}")
        for key in ("published_on", "event_on"):
            if row[key] is not None:
                date.fromisoformat(row[key])
        timestamp(row["collected_at"])
        if row["url"] is not None:
            url = urlsplit(row["url"])
            if url.scheme not in {"http", "https"} or not url.hostname:
                raise ValueError("원문 주소는 HTTP(S)만 허용합니다.")
    for row in analyses:
        result = Result(**row)
        source = records.get(result.source_id)
        if source is None or source["is_test"] is not result.is_test:
            raise ValueError(f"분석 대상 또는 테스트 여부 불일치: {result.id}")
        status = Status(result.status)
        if timestamp(result.created_at) < timestamp(source["collected_at"]):
            raise ValueError("분석 시각이 수집 시각보다 이릅니다.")
        if status == Status.COMPLETED and not (result.summary or "").strip():
            raise ValueError("완료 결과에 요약이 필요합니다.")
    return sources, analyses
