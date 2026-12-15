import json
from collections import Counter
from datetime import timedelta
from pathlib import Path

from .analysis import ENGINES, Status
from .profiles import load_profile
from .storage import load_records, timestamp


def summarize(profile: dict, sources: list, analyses: list) -> dict:
    sources = sorted(sources, key=lambda x: timestamp(x["collected_at"]), reverse=True)
    analyses = sorted(analyses, key=lambda x: timestamp(x["created_at"]), reverse=True)
    times = [timestamp(row["collected_at"]) for row in sources]
    anchor = times[0] if times else None
    window = timedelta(hours=profile["new_hours"])
    completed = {a["source_id"] for a in analyses if a["status"] == Status.COMPLETED}
    counts = Counter(row["category"] for row in sources)
    records = [
        dict(row, is_new=anchor - collected < window, analyzed=row["id"] in completed)
        for row, collected in zip(sources, times)
    ]

    # 12 half-open intervals, oldest first, ending at the latest collection.
    def bins(values, width):
        buckets = [0] * 12
        for value in values:
            age = (anchor - value) // width
            if 0 <= age < len(buckets):
                buckets[-1 - age] += 1
        return buckets

    day = timedelta(days=1)
    return {
        "profile": profile,
        "sources": records,
        "analyses": analyses,
        "as_of": anchor.isoformat() if anchor else None,
        "counts": counts,
        "metrics": {
            "total": [len(records), bins(times, day)],
            "new": [sum(row["is_new"] for row in records), bins(times, window / 12)],
            "analyzed": [len(completed), bins(
                [t for row, t in zip(records, times) if row["analyzed"]], day
            )],
        },
    }


def build(root: Path) -> Path:
    projects = []
    for path in sorted((root / "projects").glob("*/profile.yaml")):
        profile = load_profile(path)
        sources, analyses = load_records(root / "data" / profile["id"], profile)
        projects.append(summarize(profile, sources, analyses))
    if not projects:
        raise ValueError("프로젝트 프로필이 없습니다.")
    engines = [{"id": key, "name": engine.name, "status": engine.status}
               for key, engine in ENGINES.items()]
    output = root / "web" / "data" / "catalog.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({"projects": projects, "engines": engines},
                                 ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output
