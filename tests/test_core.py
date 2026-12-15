import json
import tempfile
import unittest
from pathlib import Path

from core.analysis import ENGINES, Status
from core.build import build, summarize
from core.profiles import load_profile, read_json
from core.storage import load_records

ROOT = Path(__file__).resolve().parents[1]


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.profile = load_profile(ROOT / "projects/ulsan/profile.yaml")
        self.sources, self.analyses = load_records(ROOT / "data/ulsan", self.profile)

    def test_fixture(self):
        report = summarize(self.profile, self.sources, self.analyses)
        self.assertTrue(all(x["is_test"] for x in self.sources + self.analyses))
        self.assertEqual(len(report["counts"]), 9)
        self.assertEqual(sum(report["counts"].values()), 52)
        for name, count in (("total", 52), ("new", 12), ("analyzed", 32)):
            value, trend = report["metrics"][name]
            self.assertEqual(value, count)
            self.assertEqual(sum(trend), count)
        self.assertNotIn("analyzed", self.sources[0])

    def test_time_window_and_offsets(self):
        times = ["2026-12-14T06:30:00Z", "2026-12-14T06:30:01Z", "2026-12-15T15:30:00+09:00"]
        rows = [dict(row, collected_at=t) for row, t in zip(self.sources, times)]
        report = summarize(self.profile, rows, [])
        self.assertEqual([row["is_new"] for row in report["sources"]], [True, True, False])
        self.assertEqual(report["metrics"]["new"][0], 2)

    def test_reanalysis_preserves_history(self):
        first, second = self.analyses[:2]
        results = [first, dict(first, id="repeat"), dict(second, status="failed")]
        report = summarize(self.profile, self.sources, results)
        self.assertEqual(report["metrics"]["analyzed"][0], 1)
        self.assertEqual(len(report["analyses"]), 3)

    def test_unconnected_registry(self):
        self.assertEqual(len(ENGINES), 6)
        self.assertTrue(all(e.adapter is None and e.status == Status.NOT_CONFIGURED
                            for e in ENGINES.values()))

    def test_other_project_empty_data(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            profile = dict(self.profile, id="other", name="Other", display_name="다른 프로젝트",
                           categories=[{"id": "demo", "name": "분야", "color": "#667788"}])
            path = root / "projects/other/profile.yaml"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(profile), encoding="utf-8")
            self.write_data(root / "data/other", [], [])
            other = read_json(build(root))["projects"][0]
            self.assertEqual(other["profile"], profile)
            self.assertIsNone(other["as_of"])
            self.assertEqual(other["metrics"]["total"][0], 0)

    @staticmethod
    def write_data(folder, sources, analyses):
        folder.mkdir(parents=True, exist_ok=True)
        for name, rows in [("sources", sources), ("analyses", analyses)]:
            (folder / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")

    def test_invalid_data(self):
        source, result = self.sources[0], self.analyses[0]
        invalid = [
            ([source, source], []),
            ([source], [result, result]),
            ([dict(source, category="unregistered")], []),
            ([dict(source, url="javascript:void(0)")], []),
            ([dict(source, collected_at="2026-12-15")], []),
            ([source], [dict(result, source_id="missing")]),
            ([source], [dict(result, is_test=False)]),
            ([source], [dict(result, status="unknown")]),
            ([source], [dict(result, summary="")]),
        ]
        with tempfile.TemporaryDirectory() as temp:
            for index, (sources, analyses) in enumerate(invalid):
                with self.subTest(case=index):
                    self.write_data(Path(temp), sources, analyses)
                    with self.assertRaises(ValueError):
                        load_records(Path(temp), self.profile)


if __name__ == "__main__":
    unittest.main()
