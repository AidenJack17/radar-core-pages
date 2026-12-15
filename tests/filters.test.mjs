import {readFileSync} from "node:fs";
import {test} from "node:test";
import assert from "node:assert/strict";
import {filterRecords} from "../web/filters.js";

const file = new URL("../web/data/catalog.json", import.meta.url);
const {sources} = JSON.parse(readFileSync(file, "utf8")).projects.find(p => p.profile.id === "ulsan");
const find = options => filterRecords(sources, {query: "", ...options});

test("분야, 검색어, 상태의 교집합", () => {
  const options = {category: "industry", query: " 수소 "};
  assert.equal(find({category: "industry"}).length, 10);
  assert.equal(find(options)[0].id, "sample-001");
  assert.equal(find({...options, status: "done"}).length, 1);
  assert.equal(find({...options, status: "pending"}).length, 0);
});

test("본문, 정보원과 영문 대소문자 검색", () => {
  assert.equal(find({query: "입주 수요"})[0].id, "sample-001");
  assert.equal(find({query: "산업정책 소식"}).length, 10);
  assert.ok(find({query: "ai"}).length > 0);
  assert.deepEqual(find({query: "AI"}), find({query: "ai"}));
});

test("상태별 건수와 정렬 원본 보존", () => {
  assert.equal(find({status: "new"}).length, 12);
  assert.equal(find({status: "done"}).length, 32);
  assert.equal(find({status: "pending"}).length, 20);
  assert.equal(find({sort: "oldest"})[0].id, "sample-052");
  assert.equal(find({})[0].id, "sample-001");
});
