// 앱 화면. 파이썬 함수는 window.pywebview.api로 부른다(시안 비교 때는 window.MOCK_API).
"use strict";

const state = { list: [], current: null, view: null, tab: "messages", result: null, busy: "", error: "", draft: { name: "", lines: "" }, sending: false, loginTimer: null };
const $ = (id) => document.getElementById(id);
let api = null;

const STATUS = {
  proposition: ["명제", "true"], simple: ["단순 문장", "info"], no_proposition: ["명제 없음", ""],
  held: ["보류", "held"], replaced: ["대체됨", ""], split: ["쪼갬", ""], new: ["새 문장", ""],
};
const ORIGIN = { merge: "묶음", rebuilt: "다시 만듦", split: "조각" };
const DROPPED = { corrected: "정정됨", replaced: "대체됨", dependency: "기댄 문장이 빠짐", empty_scope: "조건이나 결과에서 셀 사람이 없음" };
const KIND = { target: "판정할 대상", external: "외부 사실", other: "그 밖" };
const VALUE = (v) => (v === true ? ["참", "true"] : v === false ? ["거짓", "false"] : ["미정", "open"]);

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}
function tag(label, kind = "") { return `<span class="tag ${kind ? "tag--" + kind : ""}">${esc(label)}</span>`; }
function badge([label, kind]) { return `<span class="badge badge--${kind}">${esc(label)}</span>`; }

// 원자 ID는 길어서 화면에서는 A1, A2…로 줄이고 대응표에 원래 뜻을 보인다(6-10).
function aliases() {
  const map = {};
  (state.view?.active.atoms || []).forEach((a, i) => (map[a.id] = "A" + (i + 1)));
  return map;
}
function formula(tree, names = aliases(), top = true) {
  if (!tree) return "";
  const args = (tree.args || []).map((t) => formula(t, names, false));
  let text;
  switch (tree.op) {
    case "atom": return names[tree.id] || tree.id;
    case "not": return "¬" + args[0];
    case "count":
      if (tree.rule) {
        const who = tree.rule.exclude_subject ? `${tree.rule.exclude_subject} 제외` : "화자 포함";
        const scope = [tree.rule.event, tree.rule.predicate, who].filter(Boolean).join(", ");
        if (tree.k === "all" || tree.k === "some") return `${tree.k === "all" ? "모두" : "한 명 이상"}(${scope})`;
        return `#(${scope}) ${tree.cmp === "ge" ? "≥" : "≤"} ${tree.k}`;
      }
      return `#(${args.join(", ")}) ${tree.cmp === "ge" ? "≥" : "≤"} ${tree.k}`;
    case "imp": text = args.join(" → "); break;
    case "iff": text = args.join(" ↔ "); break;
    case "and": text = args.join(" ∧ "); break;
    case "or": text = args.join(" ∨ "); break;
    default: text = JSON.stringify(tree);
  }
  return top ? text : `(${text})`;
}
function label(id) {
  const atom = (state.view?.active.atoms || []).find((a) => a.id === id);
  return atom ? atom.label.replace(/\.$/, "") : id;
}
function evidence(ids) {
  if (!ids || !ids.length) return "";
  return `<span class="evidence">${ids.map((m) => `<button class="evidence__chip" data-message="${esc(m)}">${esc(m)}</button>`).join("")}</span>`;
}

async function call(name, ...args) {
  const result = await api[name](...args);
  if (result && result.error) throw new Error(result.error);
  return result;
}

// 사이드바 ---------------------------------------------------------------
async function refreshList() {
  state.list = await api.dialogues();
  $("dialogue-list").innerHTML = state.list.length
    ? state.list.map((d) => `<button class="sidebar__item ${d.name === state.current ? "sidebar__item--on" : ""}" data-name="${esc(d.name)}">
        <span>${esc(d.name)}</span><span class="muted">메시지 ${d.last_seq}개</span></button>`).join("")
    : `<span class="muted">대화가 없습니다</span>`;
}
async function refreshStatus() {
  const s = await api.claude_status();
  const box = $("claude-status");
  if (!s.installed) {
    box.innerHTML = `<span><span class="status-dot status-dot--off"></span>Claude Code가 없습니다</span>
      <span class="muted">설치한 뒤 앱을 다시 켜 주세요</span>`;
  } else if (!s.logged_in) {
    box.innerHTML = `<span><span class="status-dot status-dot--off"></span>Claude 로그인이 필요합니다</span>
      <button class="button button--secondary" id="login">Claude로 로그인</button>`;
    $("login").onclick = async () => {
      await call("login");
      box.insertAdjacentHTML("beforeend", `<span class="muted">브라우저에서 승인한 뒤 잠시 기다려 주세요</span>`);
      clearInterval(state.loginTimer);
      const until = Date.now() + 5 * 60 * 1000;
      state.loginTimer = setInterval(async () => {
        const again = await api.claude_status();
        if (again.logged_in || Date.now() > until) { clearInterval(state.loginTimer); refreshStatus(); }
      }, 3000);
    };
  } else {
    box.innerHTML = `<span><span class="status-dot status-dot--on"></span>Claude Code 로그인됨</span>`;
  }
  state.claude = s;
}

async function open(name) {
  state.current = name;
  state.result = null;
  const view = await call("view", name);
  // 기다리는 사이에 다른 대화를 열었으면 늦게 온 화면은 버린다.
  if (state.current !== name) return;
  state.view = view;
  $("header").hidden = false;
  $("dialogue-name").textContent = name;
  $("dialogue-summary").textContent =
    `메시지 ${state.view.summary.last_seq}개 · 활성 명제 ${state.view.active.premises.length}개`;
  await refreshList();
  render();
}

// 본문 -------------------------------------------------------------------
function render() {
  document.querySelectorAll(".tabs__tab").forEach((t) => t.classList.toggle("tabs__tab--on", t.dataset.tab === state.tab));
  $("composer").hidden = !state.current || state.tab !== "messages";
  $("header").hidden = !state.current || state.tab === "new";
  const body = $("body");
  if (state.tab === "new") return (body.innerHTML = errorBox() + newDialogueView());
  if (!state.view) return (body.innerHTML = errorBox() + `<p class="empty">왼쪽에서 대화를 고르거나 새 대화를 만드세요.</p>`);
  const busy = state.busy ? `<p class="notice">${esc(state.busy)}</p>` : "";
  body.innerHTML = errorBox() + busy + ({ messages: messagesView, premises: premisesView, ask: askView }[state.tab])();
}

function messagesView() {
  const rows = state.view.messages;
  if (!rows.length) return `<p class="empty">아직 메시지가 없습니다. 아래에서 메시지를 넣으세요.</p>`;
  return `<div class="column-head"><span>원문</span><span>문장 · 단순 문장 · 명제식</span></div>` + rows.map(messageRow).join("");
}
function messageRow(m) {
  let lines;
  if (m.status === "failed") lines = `<p class="notice notice--error">처리하지 못함: ${esc(m.failure?.reason)}</p>`;
  else if (!m.sentences.length) lines = `<span class="muted">문장 없음</span>`;
  else lines = m.sentences.map(sentenceLine).join("");
  for (const note of m.processing_notes || []) {
    lines += `<p class="notice">${esc(note.prior)} 변경 미적용 · ${esc(note.reason)}</p>`;
  }
  for (const hold of m.declaration_holds || []) {
    lines += `<p class="notice">새 항목 등록 보류 · ${esc(hold.reason)} (${esc(hold.owner)})</p>`;
  }
  return `<article class="card" id="msg-${esc(m.id)}">
    <div class="message-row__source"><span class="muted">${esc(m.id)} · ${esc(m.speaker)}</span><p>${esc(m.text)}</p></div>
    <div class="message-row__lines">${lines}</div></article>`;
}
function sentenceLine(s) {
  const [name, kind] = STATUS[s.status] || [s.status, ""];
  const tags = [tag(name, kind)];
  if (ORIGIN[s.origin]) tags.push(tag(s.merge_sources.length ? `${ORIGIN[s.origin]} ${s.merge_sources.join("+")}` : ORIGIN[s.origin], "info"));
  if (s.hearsay) tags.push(tag("전해 들은 말", "hearsay"));
  if (s.corrects.length) tags.push(tag(`${s.corrects.join(", ")} 정정`, "info"));
  if (s.corrected_by.length) tags.push(tag(`${s.corrected_by.join(", ")}에서 정정됨`, ""));
  for (const f of s.fills) tags.push(tag(`${f.from_sentence_id}에서 빌려 옴(${{ subject: "대상", event: "사건", content: "내용" }[f.field] || f.field})`, "info"));
  const text = s.status === "held" ? `${esc(s.hold_reason)}` : esc(s.simple_text || "");
  return `<div class="sentence-line"><div class="sentence-line__top"><span class="id">${esc(s.id)}</span>${tags.join("")}</div>
    ${text ? `<p>${text}</p>` : ""}${s.formula ? `<span class="formula">${esc(formula(s.formula))}</span>` : ""}</div>`;
}

function premisesView() {
  const a = state.view.active;
  const premises = a.premises.length
    ? a.premises.map((p) => `<article class="card"><div class="message-row__lines">
        <div class="sentence-line__top"><span class="id">${esc(p.id)}</span>${tag(p.said_by)}${p.hearsay ? tag("전해 들은 말", "hearsay") : ""}${evidence(p.evidence)}</div>
        <p>${esc(p.sentence)}</p><span class="formula">${esc(formula(p.formula))}</span></div></article>`).join("")
    : `<p class="muted">지금 유효한 명제가 없습니다.</p>`;
  const dropped = a.dropped.length
    ? `<table class="table"><tr><th>문장</th><th>까닭</th><th>대신한 문장</th></tr>${a.dropped.map((d) => `<tr><td class="id">${esc(d.id)}</td><td>${esc(DROPPED[d.reason] || d.reason)}</td><td class="id">${esc(d.by || "")}</td></tr>`).join("")}</table>`
    : `<p class="muted">빠진 문장이 없습니다.</p>`;
  const names = aliases();
  const atoms = a.atoms.length
    ? `<table class="table"><tr><th>기호</th><th>뜻</th><th>종류</th><th>원자 ID</th></tr>${a.atoms.map((x) => `<tr><td class="formula nowrap">${names[x.id]}</td><td>${esc(x.label)}</td><td class="nowrap">${esc(KIND[x.kind] || x.kind)}</td><td class="id">${esc(x.id)}</td></tr>`).join("")}</table>`
    : `<p class="muted">원자가 없습니다.</p>`;
  return `<h3 class="section-title">지금 유효한 명제</h3>${premises}
    <h3 class="section-title">빠진 문장</h3>${dropped}
    <h3 class="section-title">원자 대응표</h3>${atoms}`;
}

function askView() {
  const form = `<article class="card"><div class="message-row__lines">
      <div class="row"><input class="input composer__text" id="request" placeholder="예: 결국 유진은 신청해?">
        <button class="button" id="ask">묻기</button><button class="button button--secondary" id="judge-all">전체 판정</button></div>
      <details><summary class="muted">식 직접 넣기</summary>
        <div class="stack"><textarea class="input" id="formula-text" rows="3" placeholder='{"kind":"judge","goal":{"op":"atom","id":"원자 ID"},"premises":null}'></textarea>
        <div><button class="button button--secondary" id="formula-run">계산</button></div></div></details>
    </div></article>`;
  const r = state.result;
  if (!r) return form;
  if (r.error) return form + `<p class="notice notice--error">${esc(r.error)}</p>`;
  return form + (r.kind === "all" ? allView(r.data) : answerView(r.data));
}

function leanView(lean, tries) {
  if (!lean) return "";
  if (lean.status === "nothing") return `<p class="muted">Lean: 검증할 결론이 없습니다</p>`;
  const passed = lean.status === "passed";
  const claims = lean.claims || [];
  return `<article class="card"><div class="message-row__lines">
      <div class="row"><strong>Lean ${esc(lean.version || "")}</strong>${badge(passed ? ["검증 통과", "true"] : ["검증 실패", "conflict"])}
        <span class="muted">확인 ${claims.length}개 가운데 ${claims.filter((c) => c.got === c.expect).length}개가 기대와 같음</span></div>
      ${(tries || []).length ? `<span class="muted">다시 시도 ${tries.length}번: ${esc(tries.map((t) => t.errors.join("; ")).join(" / "))}</span>` : ""}
    </div></article>`;
}

function conflictView(conflict) {
  return `<div class="stack">${badge(["전제 충돌", "conflict"])}
    <span>부딪힌 발언: ${conflict.premise_ids.map((p) => `<span class="id">${esc(p)}</span>`).join(", ")}</span>
    <span class="row"><span class="muted">근거 메시지</span>${evidence(conflict.evidence)}</span></div>`;
}

function goalSide(title, x, changed) {
  let inner;
  if (x.status === "conflict") inner = conflictView(x.conflict);
  else {
    inner = `<div class="row">${badge(VALUE(x.value))}${changed ? tag("바뀜", "held") : ""}${evidence(x.evidence)}</div>`;
    if (x.condition_status || x.conditions) {
      const words = { found: "찾음", not_found: "찾지 못함", already_true: "이미 참", already_false: "이미 거짓", conflict: "전제 충돌" };
      inner += `<span class="muted">참이 되려면: ${esc(words[x.condition_status] || x.condition_status || "")}</span>`;
      inner += (x.conditions || []).map((c) => `<div class="row"><span class="formula">${esc(formula(c.formula))}</span>
        <span>${esc(conditionText(c.formula))}</span>${c.label ? tag(c.label, "hearsay") : ""}${evidence(c.evidence)}</div>`).join("");
    }
    if (x.counterexample) inner += `<span class="muted">반례(Lean): ${esc(x.counterexample.text)}</span>`;
  }
  return `<article class="card"><div class="message-row__lines"><span class="section-title">${title}</span>${inner}</div></article>`;
}
function conditionText(tree) {
  return tree.op === "not" ? `${label(tree.args[0].id)}: 거짓` : tree.op === "atom" ? `${label(tree.id)}: 참` : "";
}

function answerView(d) {
  if (d.status === "not_formulated") return `<p class="notice">요청을 지금 대화의 명제로 옮기지 못했습니다.</p>`;
  const head = d.formulation_text
    ? `<article class="card"><div class="message-row__lines"><span class="muted">세운 식</span><p>${esc(d.formulation_text)}</p>
        <span class="formula">${esc(formula(d.formulation.goal))}</span></div></article>` : "";
  if (d.status !== "answered") {
    const words = { verification_failed: "검증 실패", formulation_failed: "식을 세우지 못함" };
    return head + `<p class="notice notice--error">${esc(words[d.status] || d.status)}: ${esc((d.tries || []).map((t) => t.errors.join("; ")).join(" / "))}</p>`;
  }
  return head + `<div class="columns"><div>${goalSide("전해 들은 말을 넣은 결과", d.on, d.changed)}</div>
    <div>${goalSide("전해 들은 말을 뺀 결과", d.off, d.changed)}</div></div>` + leanView(d.lean, d.tries);
}

function allView(d) {
  if (d.status !== "answered") {
    return `<p class="notice notice--error">검증 실패: Lean으로 확인하지 못해 판정을 보이지 않습니다. ${esc((d.tries || []).map((t) => t.errors.join("; ")).join(" / "))}</p>`;
  }
  const sides = ["on", "off"].map((mode) => {
    const x = d[mode];
    const title = mode === "on" ? "전해 들은 말을 넣은 결과" : "전해 들은 말을 뺀 결과";
    if (x.status === "conflict") return `<div><article class="card"><div class="message-row__lines"><span class="section-title">${title}</span>${conflictView(x.conflict)}</div></article></div>`;
    const names = aliases();
    const rows = Object.entries(x.judgments)
      .filter(([id]) => (state.view.active.atoms.find((a) => a.id === id) || {}).kind === "target")
      .map(([id, j]) => {
        const changed = d.changed_targets.includes(id);
        const ask = j.value === null ? `<button class="button button--secondary button--small" data-condition="${esc(id)}">참이 되려면?</button>` : "";
        const cx = j.counterexample ? `<span class="muted">반례(Lean): ${esc(j.counterexample.text)}</span>` : "";
        return `<div class="sentence-line"><div class="row"><span class="formula">${names[id]}</span><span>${esc(label(id))}</span></div>
          <div class="row">${badge(VALUE(j.value))}${changed ? tag("바뀜", "held") : ""}${evidence(j.evidence)}${ask}</div>${cx}</div>`;
      }).join("");
    return `<div><article class="card"><div class="message-row__lines"><span class="section-title">${title}</span>${rows || `<span class="muted">판정할 대상이 없습니다</span>`}</div></article></div>`;
  });
  return `<div class="columns">${sides.join("")}</div>` + leanView(d.lean, d.tries);
}

function newDialogueView() {
  return `<h3 class="section-title">새 대화</h3>
    <article class="card"><div class="message-row__lines">
      <input class="input" id="new-name" placeholder="대화 이름 (영문, 숫자, _, -)" value="${esc(state.draft.name)}">
      <textarea class="input" id="new-lines" rows="10" placeholder="한 줄에 메시지 하나: 화자: 메시지&#10;LLM 답변은 화자(LLM): 메시지, 도구 출력은 화자(도구): 메시지&#10;비워 두면 빈 대화를 만듭니다">${esc(state.draft.lines)}</textarea>
      <div><button class="button" id="new-create">만들기</button></div>
    </div></article>`;
}

// 동작 -------------------------------------------------------------------
async function busy(text, work) {
  state.error = ""; state.busy = text; render();
  try { await work(); } catch (e) { state.error = e.message; }
  finally { state.busy = ""; render(); }
}
// 오류는 state에 두고 다음 동작 전까지 보인다. render()가 본문을 다시 그려도 사라지지 않는다.
function errorBox() { return state.error ? `<p class="notice notice--error">${esc(state.error)}</p>` : ""; }
function alertBox(message) { state.error = message; render(); }

async function addMessage() {
  const speaker = $("speaker").value.trim(), text = $("text").value.trim(), role = $("role").value;
  if (state.sending) return;
  if (!speaker || !text) return alertBox("화자와 메시지를 적어 주세요");
  const destination = state.current, sentText = $("text").value;
  state.sending = true; $("send").disabled = true;
  await busy("Claude Code가 메시지를 읽는 중입니다…", async () => {
    const row = await call("add_message", destination, speaker, role, text);
    if (state.current === destination) {
      if ($("text").value === sentText) $("text").value = "";
      await open(destination);
    } else {
      await refreshList();
    }
    if (row.status === "failed") throw new Error(`처리하지 못함: ${row.failure.reason}`);
  });
  state.sending = false; $("send").disabled = false;
}

const ROLE_MARK = { human: "", llm: "(LLM)", tool: "(도구)" };
function lineText(m) { return `${m.speaker}${ROLE_MARK[m.role]}: ${m.text}`; }

async function createDialogue() {
  const name = $("new-name").value.trim(), lines = $("new-lines").value;
  state.draft = { name, lines };
  await busy("대화를 만드는 중입니다…", async () => {
    const rows = lines.trim() ? await call("parse", lines) : [];
    await call("create", name);
    state.draft = { name: "", lines: "" };
    state.tab = "messages";
    await open(name);
    for (const [i, m] of rows.entries()) {
      state.busy = `Claude Code가 메시지를 읽는 중입니다 (${i + 1}/${rows.length})…`; render();
      let stored = false;
      try {
        const row = await call("add_message", name, m.speaker, m.role, m.text);
        stored = true;
        if (row.status === "failed") throw new Error(`처리하지 못함: ${row.failure.reason}`);
      } catch (e) {
        // 넣지 못한 줄은 원문으로 되돌려 "새 대화" 입력란에 남긴다. 처리하지 못한 줄은 대화에 들어갔으니 뺀다.
        const left = rows.slice(stored ? i + 1 : i);
        state.draft = { name, lines: left.map(lineText).join("\n") };
        const kept = left.length ? ` 넣지 않은 ${left.length}줄은 "새 대화" 입력란에 남겨 두었습니다.` : "";
        throw new Error(`${i + 1}번째 줄에서 멈춤: ${e.message}.${kept}`);
      } finally {
        await open(name);
      }
    }
  });
}

async function run(kind, work) {
  // 답이 오기 전에 다른 대화로 갔으면 그 답은 지금 화면에 넣지 않는다.
  const asked = state.current;
  await busy(kind === "ask" ? "Claude Code가 식을 세우고 Lean이 검증하는 중입니다…" : "계산하고 Lean으로 검증하는 중입니다…", async () => {
    let result;
    try { result = await work(); } catch (e) { result = { error: e.message }; }
    if (state.current === asked) state.result = result;
  });
}

document.addEventListener("click", async (event) => {
  const t = event.target.closest("button");
  if (!t) return;
  if (t.dataset.name || t.dataset.tab) state.error = "";
  if (t.dataset.name) { state.tab = state.tab === "new" ? "messages" : state.tab; return open(t.dataset.name); }
  if (t.dataset.tab) { state.tab = t.dataset.tab; return render(); }
  if (t.dataset.message) {
    state.tab = "messages"; render();
    const card = $("msg-" + t.dataset.message);
    if (card) { card.scrollIntoView({ block: "center" }); card.classList.add("card--flash"); setTimeout(() => card.classList.remove("card--flash"), 1500); }
    return;
  }
  if (t.dataset.condition) {
    const atom = t.dataset.condition;
    return run("formula", async () => ({ kind: "one", data: await call("condition", state.current, atom) }));
  }
  if (t.id === "new-dialogue") { state.tab = "new"; return render(); }
  if (t.id === "new-create") return createDialogue();
  if (t.id === "send") return addMessage();
  if (t.id === "ask") {
    const text = $("request").value.trim();
    if (text) return run("ask", async () => ({ kind: "one", data: await call("ask", state.current, text) }));
  }
  if (t.id === "judge-all") return run("all", async () => ({ kind: "all", data: await call("judge", state.current) }));
  if (t.id === "formula-run") {
    const text = $("formula-text").value;
    return run("formula", async () => ({ kind: "one", data: await call("formula", state.current, text) }));
  }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && e.target.id === "text" && !e.isComposing) addMessage();
});
$("demo-select").addEventListener("change", async (e) => {
  const demo = e.target.value; e.target.value = "";
  if (!demo) return;
  await busy("데모를 넣는 중입니다…", async () => { const r = await call("load_demo", demo); state.tab = "messages"; await open(r.name); });
});

async function start() {
  api = window.MOCK_API || window.pywebview.api;
  const demos = await api.demos();
  if (Array.isArray(demos)) $("demo-select").insertAdjacentHTML("beforeend", demos.map((d) => `<option value="${esc(d)}">${esc(d)}</option>`).join(""));
  await Promise.all([refreshList(), refreshStatus()]);
  render();
}
if (window.MOCK_API) start(); else window.addEventListener("pywebviewready", start);
