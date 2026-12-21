import {icon} from "./icons.js";
import {sparkline, donut} from "./charts.js";
import {filterRecords} from "./filters.js?v=2";

const $ = selector => document.querySelector(selector);
const pageSize = 8;
const mobile = matchMedia("(max-width: 960px)");
let catalog, project, categories, category, page, timer;
const choices = new Map();

function el(tag, className = "", value = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = value;
  return node;
}

function button(className, onClick, ...children) {
  const node = el("button", className);
  node.append(...children);
  node.onclick = onClick;
  return node;
}

function dateTime(value) {
  return value ? value.slice(0, 16).replace("T", " ").replaceAll("-", ".") : "—";
}

function notify(text) {
  clearTimeout(timer);
  $("#toast").textContent = text;
  $("#toast").hidden = false;
  timer = setTimeout(() => $("#toast").hidden = true, 2400);
}

function setMenu(open) {
  document.body.classList.toggle("mobile-open", mobile.matches && open);
  document.body.classList.toggle("collapsed", !mobile.matches && !open);
  $("#menu").setAttribute("aria-expanded", open);
  $("#sidebar").inert = !open;
  $(".page").inert = mobile.matches && open;
  if (mobile.matches && open) $("#close-nav").focus();
}

function closeMenu() {
  if (mobile.matches) setMenu(false);
}

function metrics() {
  const hours = project.profile.new_hours;
  const labels = [
    ["total", "stack", "전체 수집 정보", "최근 12일간 일별 수집 건수"],
    ["new", "bolt", "신규 정보", `최근 ${hours}시간의 ${hours / 12}시간별 수집 건수`],
    ["analyzed", "done", "분석 완료", "최근 12일간 수집일별 분석 완료 건수"]
  ];
  $(".metrics").replaceChildren();
  for (const [key, symbol, name, description] of labels) {
    const [value, series] = project.metrics[key];
    const card = el("div", "card metric " + key);
    const label = el("h2");
    const tile = el("span", "tile");
    tile.append(icon(symbol));
    label.append(tile, name);
    const number = el("strong", "", value.toLocaleString("ko-KR"));
    number.append(el("small", "", "건"));
    card.append(label, number, sparkline(key, series, description));
    $(".metrics").append(card);
  }
}

function navigation() {
  const {profile, counts, sources} = project;
  $("#categories").replaceChildren();
  $("#legend").replaceChildren();
  $("#sum").textContent = sources.length;
  donut($("#ring"), profile.categories, counts, sources.length);
  for (const c of profile.categories) {
    const count = counts[c.id] ?? 0;
    const select = () => {
      category = category === c.id ? "" : c.id;
      closeMenu();
      renderList();
      window.scrollTo(0, 0);
    };
    const nav = button("nav-item", select, icon(c.icon), c.name, el("span", "num", count));
    const dot = el("i");
    dot.style.background = c.color;
    const percent = sources.length ? count * 100 / sources.length : 0;
    const legend = button("legend-item", select, dot, c.name, el("b", "", count),
      el("span", "", percent.toFixed(1) + "%"));
    for (const item of [nav, legend]) item.dataset.category = c.id;
    $("#categories").append(nav);
    $("#legend").append(legend);
  }
}

function categoryLabel(row) {
  const c = categories.get(row.category);
  const tag = el("span", "category", c.name);
  tag.style.setProperty("--category", c.color);
  return tag;
}

function item(row) {
  const title = el("div", "title");
  const heading = el("span", "", row.title);
  title.append(heading);
  if (row.is_new) {
    const badge = el("span", "new-tag", "N");
    badge.setAttribute("aria-label", "신규");
    title.append(badge);
  }
  const meta = el("div", "meta");
  meta.append(categoryLabel(row), el("span", "", row.source), el("i"),
    el("time", "", dateTime(row.collected_at).slice(5)));
  if (project.mixed && row.is_test) meta.prepend(el("span", "test-label", "테스트"));
  const text = el("div", "item-text");
  text.append(title, meta);
  const status = el("span", "state" + (row.analyzed ? " complete" : ""),
    row.analyzed ? "분석 완료" : "미분석");
  return button("item", () => detail(row), text, status, icon("right"));
}

function renderList(nextPage = 1) {
  page = nextPage;
  const query = $("#search").value;
  const status = $("#status").value;
  const rows = filterRecords(project.sources, {category, query, status, sort: $("#sort").value});
  $("#home").setAttribute("aria-pressed", !category);
  for (const node of document.querySelectorAll("[data-category]")) {
    node.setAttribute("aria-pressed", node.dataset.category === category);
  }
  $("#active").hidden = !category && !query && status === "all";
  $("#active").replaceChildren(category ? categories.get(category).name : "검색·필터 적용 중", $("#reset"));
  $("#count").textContent = rows.length + "건";
  const start = (page - 1) * pageSize;
  $("#items").replaceChildren(...rows.slice(start, start + pageSize).map(item));
  if (!rows.length) $("#items").append(el("p", "empty", "조건에 맞는 정보가 없습니다."));
  const pages = Math.ceil(rows.length / pageSize);
  const paging = $("#paging");
  paging.replaceChildren();
  if (pages <= 1) return;
  function addPage(n, direction) {
    const btn = button("page-btn", () => {
      renderList(n);
      $(".feed").scrollIntoView({block: "start"});
    }, direction ? icon(direction) : String(n));
    if (direction) btn.setAttribute("aria-label", direction === "left" ? "이전 페이지" : "다음 페이지");
    if (n === page) btn.setAttribute("aria-current", "page");
    btn.disabled = n < 1 || n > pages;
    paging.append(btn);
  }
  addPage(page - 1, "left");
  const first = Math.max(1, Math.min(page - 2, pages - 4));
  for (let n = first; n <= Math.min(pages, first + 4); n++) addPage(n);
  addPage(page + 1, "right");
}

function resetList() {
  category = "";
  $("#search").value = "";
  $("#status").value = "all";
  $("#sort").value = "newest";
  closeMenu();
  renderList();
}

function showProject(p) {
  project = p;
  const {profile, sources, as_of} = p;
  document.title = profile.display_name + " | RADAR Core";
  categories = new Map(profile.categories.map(c => [c.id, c]));
  $("#project-name").textContent = profile.name;
  $("#as-of span").textContent = as_of ? dateTime(as_of) + " 기준" : "수집 이력 없음";
  const testCount = sources.filter(row => row.is_test).length;
  p.mixed = testCount > 0 && testCount < sources.length;
  $("#test").hidden = !testCount;
  $("#test").lastChild.textContent = p.mixed ? "테스트 포함" : "테스트 데이터";
  navigation();
  metrics();
  resetList();
  $("#notice").hidden = true;
  $("#dashboard").hidden = false;
  $("#settings").title = choices.get(profile.id)?.name ?? "엔진 미선택";
}

function dialog(title, ...nodes) {
  closeMenu();
  $("#modal-title").textContent = title;
  $("#modal-body").replaceChildren(...nodes);
  $("#modal").showModal();
}

function detail(row) {
  const coverage = {full:"전체 본문", partial:"일부 본문", summary:"요약", title:"제목", metadata:"메타데이터"};
  const dl = el("dl");
  const info = [
    ["자료 ID", row.id], ["정보원", row.source],
    ...(row.department ? [["담당부서", row.department]] : []),
    ["게시·발표일", row.published_on],
    ["사건 발생일", row.event_on], ["수집 시각", row.collected_at.replace("T", " ")],
    ["확보 범위", coverage[row.coverage]]
  ];
  for (const [key, value] of info) dl.append(el("dt", "", key), el("dd", "", value ?? "미상"));
  const link = el("dd", "", row.is_test ? "테스트 자료 · 원문 없음" : "미확보");
  if (/^https?:\/\//i.test(row.url)) {
    const a = el("a", "", "원문 보기 ↗");
    a.href = row.url;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    link.replaceChildren(a);
  }
  dl.append(el("dt", "", "원문 주소"), link);
  const results = project.analyses.filter(a => a.source_id === row.id);
  const history = el("section", "history");
  history.append(el("h3", "", "분석 이력"));
  if (!results.length) history.append(el("p", "", "분석 결과가 없습니다."));
  for (const a of results) {
    history.append(el("p", "", a.summary || a.status),
      el("small", "", [a.is_test ? "테스트 결과" : a.status, a.engine_id, a.model,
        a.prompt_version, dateTime(a.created_at)].join(" · ")));
  }
  dialog(row.is_test ? "정보 상세 · 테스트 데이터" : "정보 상세", categoryLabel(row),
    el("h3", "article-title", row.title), dl, el("h3", "", "원천 정보"),
    el("p", "", row.content || "내용 미확보"), history);
}

function selectProject() {
  dialog("프로젝트 선택", ...catalog.projects.map(p => {
    const labels = el("div");
    labels.append(el("b", "", p.profile.display_name), el("small", "", p.profile.name));
    const option = button("option", () => {
      $("#modal").close();
      if (project !== p) showProject(p);
    }, icon("grid"), labels);
    option.setAttribute("aria-pressed", p === project);
    if (p === project) option.append(icon("check"));
    return option;
  }));
}

function selectEngine() {
  const id = project.profile.id;
  const list = el("div");
  for (const engine of catalog.engines) {
    const option = button("option", () => {
      choices.set(id, engine);
      $("#settings").title = engine.name;
      for (const child of list.children) child.setAttribute("aria-pressed", child === option);
    }, el("i", "radio"), engine.name, el("span", "connection",
      engine.status === "not_configured" ? "미연결" : engine.status));
    option.setAttribute("aria-pressed", choices.get(id)?.id === engine.id);
    list.append(option);
  }
  dialog("AI 엔진 설정",
    el("p", "help", "모든 엔진이 미연결 상태입니다. 엔진을 선택해도 분석은 실행되지 않습니다. 탭을 닫거나 페이지를 새로고침하면 선택이 초기화됩니다."),
    list);
}

async function load() {
  $("#refresh").disabled = true;
  try {
    const response = await fetch("./data/catalog.json", {cache: "no-store"});
    if (!response.ok) throw new Error(String(response.status));
    const previous = project?.profile.id;
    catalog = await response.json();
    showProject(catalog.projects.find(p => p.profile.id === previous) ?? catalog.projects[0]);
    if (previous) notify("데이터를 다시 불러왔습니다.");
  } catch (error) {
    $("#notice").hidden = false;
    $("#notice").textContent = "자료를 불러오지 못했습니다. radar.py로 다시 빌드한 뒤 새로고침해 주세요.";
    console.error(error);
  } finally {
    $("#refresh").disabled = false;
    $("#project").disabled = $("#settings").disabled = $("#home").disabled = !project;
  }
}

for (const element of document.querySelectorAll("[data-icon]")) element.prepend(icon(element.dataset.icon));
$("#menu").onclick = () => setMenu($("#sidebar").inert);
$("#close-nav").onclick = $("#shade").onclick = closeMenu;
mobile.onchange = () => setMenu(!mobile.matches);
setMenu(!mobile.matches);
document.addEventListener("keydown", e => { if (e.key === "Escape") closeMenu(); });
$("#close").onclick = () => $("#modal").close();
$("#project").onclick = selectProject;
$("#settings").onclick = selectEngine;
$("#refresh").onclick = load;
$("#home").onclick = () => { resetList(); window.scrollTo(0, 0); };
$("#reset").onclick = resetList;
$("#search").oninput = $("#status").onchange = $("#sort").onchange = () => renderList();
load();
