# 계획 문서 (확정판)

12/9에 확정한 PRD와 Todo입니다. 두 사람이 각자 만든 판(lumos0107 판 PR #39, lgosoup 판 PR #37)을 비교해 합쳤고(PR #41), 회의에서 확인하려던 항목은 합친 판이 고른 값으로 확정했습니다([PRD 9장](prd.md)). PRD와 Todo는 각자 전체를 만든 뒤 비교해 더 나은 쪽을 합친다는 규칙(`CONTRIBUTING.md` 9장 나 4), PR #35)에 따른 것입니다.

| 파일 | 내용 |
|---|---|
| [prd.md](prd.md) | 확정 PRD(수업 템플릿 0~10번). 핵심 기능, 만들지 않는 것, 완성 기준 |
| [todo.md](todo.md) | 확정 Todo 6단계. 단계-순번, PRD 번호, P1~P3, 확인 방법, 단계별 목표일 |
| [history/merge_notes.md](history/merge_notes.md) | 어느 판에서 무엇을 가져왔는지, 뺀 것과 이유 |
| [history/lumos0107/](history/lumos0107/) | lumos0107 판 원본(12/5~12/6, PR #39) |
| [history/lgosoup/](history/lgosoup/) | lgosoup 판 원본(12/5, PR #37, PR #42에서 고침) |

1) 대표 시연은 전해 들은 말 켬·끔과 "확정되려면?" 조건 찾기 둘 다입니다(lgosoup 12/6 데일리의 절충안).
2) 12/9 팀 결정으로 웹 화면과 함께 MCP 도구 `judge_case`를 P1로 만듭니다.
3) 확정 뒤 고칠 일이 생기면 이슈와 PR로 고치고, 무엇을 왜 바꿨는지 PR에 남깁니다.
4) 12/9 오후에 범위를 넓혔습니다(이슈 #52). 참석만이 아니라 참·거짓으로 말할 수 있는 약속·주장 전반과 수량 조건(인원, 금액)을 다룹니다. 시연과 정답은 참석 예입니다. 명제식 꼴은 처음부터 전부 구현합니다.
5) `history/` 안의 문서는 그때의 기록이라 내용은 고치지 않습니다. 그 안에 나오는 `docs/plan/merged/`, `docs/plan/lumos0107/`, `docs/plan/lgosoup/`는 지금 각각 `docs/plan/`, `docs/plan/history/lumos0107/`, `docs/plan/history/lgosoup/`입니다.
