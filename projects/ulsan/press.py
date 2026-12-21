"""Collect the first page of Ulsan's official press-release board."""
import re
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import Request, urlopen

from core.build import build
from core.profiles import load_profile
from core.storage import load_records, write_json

HOSTS = {"www.ulsan.go.kr", "ulsan.go.kr"}
HEADERS = ["번호", "제목", "담당부서", "작성일자", "조회수"]
DETAIL_PATHS = {"/u/rep/bbs/view.do", "/u/rep/bbs/view.ulsan"}
SEOUL = timezone(timedelta(hours=9))
FALLBACK_CATEGORY = "unclassified"


@dataclass(frozen=True)
class Release:
    post_id: str
    title: str
    department: str | None
    published_on: str
    url: str


class PressTable(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headers = []
        self.rows = []
        self.inside_table = False
        self.inside_row = False
        self.cell = None
        self.cells = []
        self.links = []
        self.found = False

    def handle_starttag(self, tag, attrs):
        if tag == "table" and not self.found:
            self.inside_table = True
            self.headers = []
        if not self.inside_table:
            return
        if tag == "tr":
            self.inside_row = True
            self.cells = []
            self.links = []
        if self.inside_row and tag in ("td", "th"):
            self.cell = []
        if tag == "a" and self.headers == HEADERS and self.cell is not None and len(self.cells) == 1:
            self.links.append(dict(attrs).get("href", ""))

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if not self.inside_table:
            return
        if tag in ("td", "th") and self.cell is not None:
            value = " ".join("".join(self.cell).split())
            if tag == "th":
                self.headers.append(value)
            else:
                self.cells.append(value)
            self.cell = None
        if tag == "tr":
            if self.headers == HEADERS and self.cells:
                self.rows.append((self.cells, self.links))
            self.inside_row = False
        if tag == "table":
            self.found = self.headers == HEADERS
            self.inside_table = False


def parse_releases(html: str, list_url: str) -> list[Release]:
    parser = PressTable()
    parser.feed(html)
    parser.close()
    if not parser.found or not parser.rows:
        raise ValueError("보도자료 목록에서 게시물을 확인할 수 없습니다.")
    board = parse_qs(urlsplit(list_url).query)["bbsId"]
    releases = []
    for cells, links in parser.rows:
        if len(cells) != len(HEADERS) or len(links) != 1:
            raise ValueError("보도자료 목록의 열 또는 상세 링크 구조가 변경되었습니다.")
        _, title, department, posted, _ = cells
        url = urljoin(list_url, links[0])
        parsed = urlsplit(url)
        query = parse_qs(parsed.query)
        post_ids = query.get("dataId", [])
        if (not title or parsed.scheme != "https" or parsed.netloc not in HOSTS
                or parsed.path not in DETAIL_PATHS or query.get("bbsId") != board
                or len(post_ids) != 1 or not re.fullmatch(r"[0-9]+", post_ids[0])):
            raise ValueError("제목 또는 울산시 보도자료 게시물 ID가 올바르지 않습니다.")
        published_on = date.fromisoformat(posted.replace(".", "-")).isoformat()
        releases.append(Release(post_ids[0], title, department or None, published_on, url))
    return releases


def fetch_releases(list_url: str) -> list[Release]:
    request = Request(list_url, headers={"User-Agent": "RADAR-Core/1.0 (Ulsan public press reader)"})
    with urlopen(request, timeout=20) as response:
        if urlsplit(response.geturl()).netloc not in HOSTS:
            raise ValueError("울산시 공식 도메인 외부로 이동한 응답입니다.")
        html = response.read().decode(response.headers.get_content_charset() or "utf-8")
    return parse_releases(html, list_url)


def append_releases(sources: list, releases: list[Release], config: dict, collected_at: str) -> tuple[list, int]:
    known = {row["id"] for row in sources}
    additions = []
    for article in releases:
        key = "ulsan-press-" + article.post_id
        if key in known:
            continue
        known.add(key)
        additions.append({
            "id": key,
            "is_test": False,
            "category": config["department_categories"].get(article.department, FALLBACK_CATEGORY),
            "title": article.title,
            "content": "",
            "source": config["name"],
            "department": article.department,
            "coverage": "title",
            "url": article.url,
            "published_on": article.published_on,
            "event_on": None,
            "collected_at": collected_at,
        })
    return sources + additions, len(additions)


@contextmanager
def collection_lock(directory: Path):
    path = directory / ".press-collection.lock"
    try:
        path.touch(exist_ok=False)
    except FileExistsError:
        raise ValueError(f"수집 잠금이 있습니다. 다른 수집 작업이 끝났는지 확인하세요: {path}") from None
    try:
        yield
    finally:
        path.unlink()


def collect(root: Path) -> tuple[int, int, Path]:
    profile = load_profile(root / "projects" / "ulsan" / "profile.yaml")
    config = profile["press_board"]
    categories = {item["id"] for item in profile["categories"]}
    if not ({FALLBACK_CATEGORY} | set(config["department_categories"].values())) <= categories:
        raise ValueError("보도자료 분류에 프로필에 없는 분야가 지정되었습니다.")
    directory = root / "data" / "ulsan"
    with collection_lock(directory):
        sources, _ = load_records(directory, profile)
        releases = fetch_releases(config["list_url"])
        collected_at = datetime.now(SEOUL).isoformat(timespec="seconds")
        updated, added = append_releases(sources, releases, config, collected_at)
        if added:
            write_json(directory / "sources.json", updated)
        output = build(root)
    return added, len(releases) - added, output
