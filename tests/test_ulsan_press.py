import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core.profiles import load_profile, read_json
from core.storage import write_json
from projects.ulsan.press import append_releases, collect, parse_releases

ROOT = Path(__file__).resolve().parents[1]
PROFILE_PATH = ROOT / "projects" / "ulsan" / "profile.yaml"
PROFILE = load_profile(PROFILE_PATH)
CONFIG = PROFILE["press_board"]
LIST_URL = CONFIG["list_url"]

TABLE_START = """
<table><tr><th>다른 메뉴</th></tr><tr><td>무시</td></tr></table>
<table><thead><tr>
<th>번호</th><th>제목</th><th>담당부서</th><th>작성일자</th><th>조회수</th>
</tr></thead><tbody>
"""


def html_row(post_id, title, department):
    bbs = "BBS_0000000000000027"
    return f"""<tr><td>999</td>
    <td><a href="./view.do?mId=001004003001000000&amp;bbsId={bbs}&amp;dataId={post_id}">
    {title}</a><img alt="새글"></td>
    <td>{department}</td><td>2026.12.21</td><td>100</td></tr>"""


def sample_page():
    rows = html_row("90001", "박물관 &amp; <strong>전시</strong>", "울산박물관")
    rows += html_row("90002", "복합 사업 보고", "담당 미확인")
    return TABLE_START + rows + "</tbody></table>"


class PressCollectionTests(unittest.TestCase):
    def test_parse_board_columns(self):
        first, second = parse_releases(sample_page(), LIST_URL)
        self.assertEqual(first.post_id, "90001")
        self.assertEqual(first.title, "박물관 & 전시")
        self.assertEqual(first.department, "울산박물관")
        self.assertEqual(first.published_on, "2026-12-21")
        self.assertIn("dataId=90001", first.url)
        self.assertEqual(second.post_id, "90002")

    def test_merge_skips_stored_and_repeated_post_ids(self):
        first, second = parse_releases(sample_page(), LIST_URL)
        previous = {"id": "ulsan-press-90001", "category": "government"}
        updated, count = append_releases([previous], [first, second, second], CONFIG, "2026-12-21T22:00:00+09:00")
        self.assertEqual(count, 1)
        self.assertEqual(updated[0], previous)
        self.assertEqual(updated[1]["category"], "unclassified")
        self.assertFalse(updated[1]["is_test"])

    def test_rejects_unrecognized_page_and_bad_links(self):
        for html in ("<html>접속 오류</html>", sample_page().replace("90002", "oops"),
                     sample_page().replace("./view.do", "https://example.org/u/rep/bbs/view.do"),
                     sample_page().replace("2026.12.21", "2026.02.30")):
            with self.subTest(html=html):
                with self.assertRaises(ValueError):
                    parse_releases(html, LIST_URL)

    def test_repeat_collection_preserves_source_and_catalog(self):
        with tempfile.TemporaryDirectory() as temporary, patch(
            "projects.ulsan.press.fetch_releases", return_value=parse_releases(sample_page(), LIST_URL)
        ):
            root = Path(temporary)
            profile = root / "projects/ulsan/profile.yaml"
            profile.parent.mkdir(parents=True)
            profile.write_bytes(PROFILE_PATH.read_bytes())
            source_path = root / "data/ulsan/sources.json"
            source_path.parent.mkdir(parents=True)
            write_json(source_path, [])
            write_json(source_path.with_name("analyses.json"), [])
            added, skipped, catalog = collect(root)
            self.assertEqual((added, skipped), (2, 0))
            saved = (source_path.read_bytes(), catalog.read_bytes())
            self.assertEqual(collect(root)[:2], (0, 2))
            self.assertEqual((source_path.read_bytes(), catalog.read_bytes()), saved)
            project = read_json(catalog)["projects"][0]
            self.assertEqual(project["counts"], {"culture": 1, "unclassified": 1})
