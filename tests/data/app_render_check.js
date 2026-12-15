// 앱 화면 스크립트(app.js)에 실제 판정 결과를 넣어, 화면에 무엇이 그려지는지 센다.
// 쓰는 법: node app_render_check.js <app.js 경로> <입력 JSON 경로>. 결과를 JSON 한 줄로 낸다.
// 입력: { view: 화면 내용, all: 전체 판정 결과, one: 식 하나의 결과 }
"use strict";
const fs = require("fs");
const vm = require("vm");

const elements = {};
const element = () => ({
  hidden: false, innerHTML: "", textContent: "", value: "", disabled: false, dataset: {},
  classList: { toggle() {}, add() {}, remove() {} },
  addEventListener() {}, insertAdjacentHTML() {}, scrollIntoView() {},
});
globalThis.document = {
  getElementById: (id) => (elements[id] ||= element()),
  querySelectorAll: () => [],
  addEventListener() {},
};
globalThis.window = { addEventListener() {} };
globalThis.input = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));

vm.runInThisContext(fs.readFileSync(process.argv[2], "utf8"), { filename: "app.js" });
vm.runInThisContext(`(() => {
  const count = (html, text) => html.split(text).length - 1;
  const seen = (html) => ({
    with_hearsay: count(html, "전해 들은 말을 넣은 결과"),
    without_hearsay: count(html, "전해 들은 말을 뺀 결과"),
    changed_marks: count(html, ">바뀜<"),
    true_marks: count(html, ">참<"),
    open_marks: count(html, ">미정<"),
    lean_passed: count(html, ">검증 통과<"),
    lean_failed: count(html, "검증 실패"),
    counterexamples: count(html, "반례(Lean)"),
  });
  state.view = input.view;
  const out = { all: seen(allView(input.all)), one: seen(answerView(input.one)) };
  out.one.formulation_text_shown = answerView(input.one).includes(esc(input.one.formulation_text));
  console.log(JSON.stringify(out));
})();`);
