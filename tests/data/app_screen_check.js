// 앱 화면 스크립트(app.js)를 화면 없이 불러, 대화를 바꾸는 사이에 늦게 온 응답이 어디에 들어가는지 본다.
// 쓰는 법: node app_screen_check.js <app.js 경로>. 결과를 JSON 한 줄로 낸다.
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
// 응답을 시험이 정한 때에 돌려주려고, 부른 것마다 풀어 줄 함수를 모아 둔다.
globalThis.waiting = {};
const later = (key) => new Promise((resolve) => (globalThis.waiting[key] = resolve));
globalThis.window = {
  addEventListener() {},
  MOCK_API: {
    demos: async () => [],
    dialogues: async () => [],
    claude_status: async () => ({ installed: true, logged_in: true }),
    view: (name) => later("view:" + name),
    ask: (name) => later("ask:" + name),
  },
};

vm.runInThisContext(fs.readFileSync(process.argv[2], "utf8"), { filename: "app.js" });
vm.runInThisContext(`(async () => {
  const view = (tag) => ({ tag, summary: { last_seq: 1 }, active: { premises: [], atoms: [] }, messages: [] });
  const settle = () => new Promise((resolve) => setTimeout(resolve, 0));
  const out = {};

  // 1) A에서 묻고, 답이 오기 전에 B로 간다. A의 답이 B 화면에 들어가면 안 된다.
  let opening = open("A"); await settle(); waiting["view:A"](view("A")); await opening;
  const asking = run("ask", async () => ({ kind: "one", data: await call("ask", state.current, "q") }));
  await settle();
  opening = open("B"); await settle(); waiting["view:B"](view("B")); await opening;
  waiting["ask:A"]({ status: "answered", from: "A" }); await asking;
  out.result_shown_on_other_dialogue = state.result;

  // 2) A를 누르고 바로 B를 누른다. A의 화면 응답이 늦게 와도 화면은 B여야 한다.
  const first = open("A"); await settle();
  const second = open("B"); await settle();
  waiting["view:B"](view("B")); await second;
  waiting["view:A"](view("A")); await first;
  out.current = state.current;
  out.view = state.view.tag;

  // 3) 같은 대화에 머물면 답이 그대로 보인다.
  const again = run("ask", async () => ({ kind: "one", data: await call("ask", state.current, "q") }));
  await settle();
  waiting["ask:B"]({ status: "answered", from: "B" }); await again;
  out.result_on_same_dialogue = state.result && state.result.data.from;

  console.log(JSON.stringify(out));
})().catch((error) => { console.error(error); process.exit(1); });`);
