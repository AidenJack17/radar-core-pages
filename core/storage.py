from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

from .analysis import Result, Status
from .profiles import index_by_id, read_json

COVERAGE = {"full", "partial", "summary", "title", "metadata"}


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
