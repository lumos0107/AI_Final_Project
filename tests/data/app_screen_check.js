// 앱 화면 스크립트(app.js)를 화면 없이 불러, 대화를 바꾸는 사이에 늦게 온 응답이 어디에 들어가는지와
// 여러 줄을 넣다 멈췄을 때 남은 줄이 어디에 남는지 본다.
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
    view: (name) => (name === "made" ? Promise.resolve(globalThis.madeView) : later("view:" + name)),
    ask: (name) => later("ask:" + name),
    parse: async () => globalThis.rows,
    create: async (name) => ({ dialogue_id: name }),
    add_message: async (name, speaker) => globalThis.replies[speaker],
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

  // 4) 세 줄을 넣다 둘째 줄에서 멈춘다. 넣지 못한 줄은 원문으로 "새 대화" 입력란에 남는다.
  globalThis.madeView = view("made");
  globalThis.rows = [
    { speaker: "가", role: "human", text: "첫 줄" },
    { speaker: "나", role: "llm", text: "둘째 줄" },
    { speaker: "다", role: "tool", text: "셋째 줄" },
  ];
  const fill = () => { $("new-name").value = "made"; $("new-lines").value = "아무 글"; };
  globalThis.replies = { 가: { status: "processed" }, 나: { status: "failed", failure: { reason: "읽지 못함" } } };
  fill(); await createDialogue();
  out.left_after_failed_read = state.draft.lines;
  globalThis.replies = { 가: { status: "processed" }, 나: { error: "Claude Code에 로그인하지 않았습니다" } };
  fill(); await createDialogue();
  out.left_after_error = state.draft.lines;
  out.error_names_the_line = state.error.startsWith("2번째 줄에서 멈춤");

  // 전송을 기다리며 새로 입력한 줄과 처음 불러오기에 실패한 이유는 남아야 한다.
  $("speaker").value = "가"; $("text").value = "앞 메시지";
  globalThis.replies.가 = new Promise((resolve) => { waiting.send = resolve; });
  const pending = addMessage();
  $("text").value = "다음 메시지";
  waiting.send({status: "processed"}); await pending;
  out.next_message = $("text").value;
  state.view = null; state.current = null; state.tab = "messages";
  await busy("데모 불러오기", async () => { throw new Error("불러오기 실패"); });
  out.first_error_visible = $("body").innerHTML.includes("불러오기 실패");
  const warnings = messageRow({
    id: "m2", speaker: "가", text: "다시", sentences: [],
    processing_notes: [{ prior: "m1.s1", reason: "앞말 <유지>" }],
    declaration_holds: [{ owner: "new_entities.events[0]", reason: "이름 없음" }],
  });
  out.notes = warnings.includes("m1.s1") && warnings.includes("앞말 &lt;유지&gt;");
  out.holds = warnings.includes("이름 없음");
  console.log(JSON.stringify(out));
})().catch((error) => { console.error(error); process.exit(1); });`);
