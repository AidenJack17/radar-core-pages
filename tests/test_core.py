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
        sources = [row for row in self.sources if row["is_test"]]
        analyses = [row for row in self.analyses if row["is_test"]]
        report = summarize(self.profile, sources, analyses)
        self.assertEqual(len(report["counts"]), 9)
        self.assertEqual(sum(report["counts"].values()), 52)
        for name, count in (("total", 52), ("new", 12), ("analyzed", 32)):
            value, trend = report["metrics"][name]
            self.assertEqual(value, count)
            self.assertEqual(sum(trend), count)
        self.assertNotIn("analyzed", self.sources[0])

    def test_official_press_releases(self):
        expected = {
            "185860": ("culture", "울산박물관", "2026-12-18"),
            "185677": ("environment", "에너지산업과", "2026-12-10"),
            "185537": ("city", "광역트램교통과", "2026-12-03"),
            "185070": ("economy", "예산담당관", "2026-11-11"),
            "184531": ("government", "자치행정과", "2026-10-15"),
        }
        report = summarize(self.profile, self.sources, self.analyses)
        official = [row for row in report["sources"]
                    if row["id"].removeprefix("ulsan-press-") in expected]
        self.assertEqual(len(official), 5)
        for row in official:
            post_id = row["id"].removeprefix("ulsan-press-")
            self.assertFalse(row["is_test"])
            self.assertEqual((row["category"], row["department"], row["published_on"]),
                             expected[post_id])
            self.assertIn(f"dataId={post_id}&", row["url"])
            self.assertFalse(row["analyzed"])
            self.assertEqual(row["coverage"], "title")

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

    def test_public_build_filters_records_before_aggregation(self):
        sample = dict(self.sources[0], collected_at="2026-12-22T12:00:00+09:00")
        real = next(row for row in self.sources if not row["is_test"])
        real = dict(real, collected_at="2026-12-19T12:00:00+09:00")
        sample_result = dict(self.analyses[0], created_at=sample["collected_at"])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            profile_path = root / "projects/ulsan/profile.yaml"
            profile_path.parent.mkdir(parents=True)
            profile_path.write_text(json.dumps(self.profile), encoding="utf-8")
            self.write_data(root / "data/ulsan", [sample, real], [sample_result])
            web_dir = root / "web"
            web_dir.mkdir()
            (web_dir / "index.html").write_text("<h1>RADAR</h1>", encoding="utf-8")
            development = build(root)
            fixture_copy = development.with_name("fixture.json")
            fixture_copy.write_text("[]", encoding="utf-8")
            snapshot = development.read_bytes()

            public = build(root, public_dir=root / "published")
            project = read_json(public)["projects"][0]
            self.assertEqual([row["id"] for row in project["sources"]], [real["id"]])
            self.assertEqual(project["analyses"], [])
            self.assertEqual(project["counts"], {real["category"]: 1})
            self.assertEqual(project["as_of"], real["collected_at"])
            self.assertEqual([project["metrics"][key][0] for key in ("total", "new", "analyzed")],
                             [1, 1, 0])
            self.assertTrue((public.parent.parent / "index.html").is_file())
            self.assertFalse(public.with_name("fixture.json").exists())
            self.assertEqual(development.read_bytes(), snapshot)
            self.assertEqual(read_json(root / "data/ulsan/sources.json"), [sample, real])
            self.assertEqual(read_json(root / "data/ulsan/analyses.json"), [sample_result])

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
            ([dict(source, department=" ")], []),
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
