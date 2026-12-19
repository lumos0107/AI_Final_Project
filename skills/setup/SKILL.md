---
name: setup
description: dialogue-propositions 플러그인을 처음 설치했을 때, 또는 판정에서 "lean 명령을 찾지 못했습니다"나 Lean 판이 맞지 않는다는 검증 실패가 나올 때 쓴다. uv와 Lean이 있는지 확인하고, 없으면 사용자에게 물은 뒤 설치하고, 도구가 연결됐는지 확인한다.
---

# dialogue-propositions 설치 확인

플러그인을 설치하면 MCP 서버(dialogue-propositions)와 Skill이 함께 들어온다. MCP 서버는 이 PC에서 돌고 대화 DB도 이 PC에 저장한다. 판정을 검증하려면 이 PC에 Lean이 있어야 한다. 아래를 차례로 확인한다.

## 지킬 것

1. 설치 명령은 실행하기 전에 무엇을 까는지 사용자에게 말하고 허락을 받는다.
2. 이미 있는 것은 다시 깔지 않는다.
3. 끝나면 무엇이 있었고 무엇을 깔았는지 한 줄씩 알린다.

## 1. uv

`uv --version`을 실행한다. 없으면 [uv 설치 안내](https://docs.astral.sh/uv/getting-started/installation/)의 명령으로 설치한다. MCP 서버는 `uvx`로 뜨므로 uv가 없으면 도구가 연결되지 않는다.

## 2. Lean

검증에는 Lean 4.36.0을 쓴다. 판은 서버가 고정해 두었고 다른 판이면 검증 실패로 답한다.

1. `elan --version`을 실행한다.
2. elan이 있으면 `elan toolchain install leanprover/lean4:v4.36.0`을 실행한다.
3. elan이 없으면 [Lean 설치 안내](https://lean-lang.org/install/manual/)에 있는 elan 설치 명령을 운영체제에 맞게 실행한 뒤 2번을 한다. 설치 뒤 새 터미널에서 `elan --version`이 되는지 본다.
4. Lean을 깔 수 없는 PC라면, 따로 올려 둔 Lean 검증 서버의 주소를 사용자가 갖고 있는지 묻는다. 있으면 저장소 README 7장 "마."의 방법으로 MCP 서버의 `--lean`에 그 주소를 준다.

## 3. 도구 연결 확인

1. uv나 Lean을 새로 깔았으면 사용자에게 Claude Code를 다시 열어 달라고 한다. MCP 서버는 Claude Code가 켜질 때 뜬다.
2. `list_dialogues`를 부른다. 목록(비어 있어도 됨)이 오면 연결된 것이다.
3. 대화 DB는 사용자 홈 폴더의 `.dialogue-propositions/dialogues`에 생긴다고 알린다.

## 4. 써 보기

사용자가 원하면 짧은 대화를 하나 받아 `dialogue-propositions` Skill의 순서대로 넣고 `judge_dialogue`로 판정을 받는다. Lean 검증 결과가 `passed`면 설치가 끝난 것이다.
