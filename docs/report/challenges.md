# 도전과 해결

작업 중에 만난 문제와 해결 과정, AI가 틀렸을 때 바로잡은 과정입니다. 문제 하나가 [이슈 #80](https://github.com/lumos0107/AI_Final_Project/issues/80)의 댓글 하나이고, 댓글마다 어떤 상황에서 어떤 문제를 만났는지, 어떻게 해결했는지, AI가 틀린 경우 누가 어떻게 알아챘는지를 적었습니다. 주제를 정하던 때(11/17~11/24)의 기록은 [AI가 틀린 곳과 바로잡은 과정](../ideation/03_ai_corrections.md)에 있습니다.

| 묶음 | 문제 수 |
|---|---|
| 주제 정하기와 문서 | 7 |
| AI가 지시와 규칙을 어김 | 11 |
| 협업, PR, CI | 10 |
| 1~3단계: 대화 읽기, 단순 문장, 명제식 | 12 |
| 4~5단계: 명제 계산, 의미 파악, Lean 검증 | 3 |
| 6단계: 앱, MCP 서버, Skill, 디자인, 서버 | 11 |
| 7단계와 마감 주: 완성 기준, 실제 모델 확인 | 3 |
| 확장 기능: 비교 조건과 여러 사람을 가리키는 말 | 2 |
| 합계 | 59 |

## 주제 정하기와 문서

| 문제 | 올린 사람 |
|---|---|
| [각자 만든 PRD·Todo를 합치는 과정 (12/5~12/9)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7627228202) | lgosoup |
| [12/9 회의에서 맞춘 내용이 PRD·Todo에 반영되지 않음 (12/10~12/11)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7627228554) | lgosoup |
| [채점 기준 2번·3번을 챙기지 못함 (12/11)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7627228823) | lgosoup |
| [규칙 문서를 다 읽지 않고 올림, 닫은 PR에 남은 틀린 문구 (11/22)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795172) | lgosoup |
| [출처와 비슷한 사례를 원문 확인 없이 옮김 (11/22~12/2)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795322) | lgosoup |
| [AI가 만든 평가 기준이 주제 후보의 점수를 바꿈 (11/26~11/27)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795491) | lgosoup |
| [사람의 아이디어를 옮기며 AI가 요소를 더함 (11/26~11/29)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795639) | lgosoup |

## AI가 지시와 규칙을 어김

| 문제 | 올린 사람 |
|---|---|
| [바로잡은 것을 AI가 되풀이해 어김: 지시 목록과 hook, 그리고 우리 주제 (12/4~12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795801) | lgosoup |
| [hook에 막힌 AI가 글자를 바꿔 피해 감 (12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645795952) | lgosoup |
| [도전과 해결로 올리라고 한 문제를 AI가 레포 이슈가 아니라 로컬 문서에 적음 (12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645881203) | lgosoup |
| [옛 자료를 막으려고 만든 hook이 새 PRD·Todo까지 막음 (12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7646124028) | lgosoup |
| [대상 브랜치를 묻지 않고 AI가 새 브랜치와 PR을 만듦 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7700908737) | lgosoup |
| [AI가 옮겨 쓴 지침 두 개가 서로 달라 한쪽만 따름 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7701164619) | lgosoup |
| [AI가 커밋 본문 규칙을 한 문서만 보고 씀 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7704611198) | lgosoup |
| [AI가 커밋의 「AI·사람」 줄에 기준을 사람이 정했다고 적음 (12/18)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869057143) | lumos0107 |
| [AI가 쓴 작업 지시가 결과를 틀리게 만듦 (12/10~12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710094700) | lumos0107 |
| [AI에게 보낸 작업 지시가 중간에 잘리거나 두 번 들어감 (12/11)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710096892) | lumos0107 |
| [AI가 같이 쓰는 이슈·PR을 상대 동의 없이 닫으려 함 (12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710132210) | lumos0107 |

## 협업, PR, CI

| 문제 | 올린 사람 |
|---|---|
| [상대 승인 없이 합친 PR 9개 (12/9~12/12)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7674442025) | lgosoup |
| [승인 없이 합친 PR 9개, 그중 4개는 AI가 관리자 권한으로 합침 (12/9~12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7674462116) | lumos0107 |
| [옛 설계로 쌓은 PR 10개를 닫고 처음부터 다시 만듦 (12/10~12/15)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710090067) | lumos0107 |
| [층층이 쌓은 PR이 서로 막고 CI도 안 돎 (12/12~12/15)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710115945) | lumos0107 |
| [CI가 확인을 건너뛰고도 초록불이었음: 잠금 파일, 데모 재생, Lean 시험 (12/13~12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710125620) | lumos0107 |
| [합치기를 기다리던 PR 위에서 돌려 보지 않아 main CI 시험 2개가 실패함 (12/18, 7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869056961) | lumos0107 |
| [점검하는 AI가 저장소를 직접 읽지 못해 자료를 묶어 보냄 (12/13 전까지)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710098961) | lumos0107 |
| [AI 리뷰가 틀린 고치는 법을 알려 줌 (12/13, [#89](https://github.com/lumos0107/AI_Final_Project/pull/89))](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710123735) | lumos0107 |
| [공개 글 금지어 hook이 실제로는 안 막고 있었음 (12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710119845) | lumos0107 |
| [단계 점검 Skill 첫 판이 늘 실패함 (12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710121815) | lumos0107 |

## 1~3단계: 대화 읽기, 단순 문장, 명제식

| 문제 | 올린 사람 |
|---|---|
| [비용 때문에 실제 LLM을 거의 부르지 못함 (12/10~12/14)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710092336) | lumos0107 |
| [작은 로컬 모델이 형식을 자주 어겨, 두 방식 중 어느 쪽이 나은지 가르지 못함 (12/11, 옛 설계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710101168) | lumos0107 |
| [Windows 줄바꿈 때문에 모델 응답 원문이 바뀜 (12/11, 옛 설계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710103178) | lumos0107 |
| [AI의 판정이 점검 지적을 잘못 물리쳤다가 반론으로 뒤집힘 (12/11, 옛 설계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710105343) | lumos0107 |
| [다시 시킨 LLM 답이 발언 하나를 빼먹으면 그 발언이 조용히 사라짐 (12/12, 1단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710107419) | lumos0107 |
| [인원 조건이 엉뚱한 행동을 셈 (12/12~12/13, 3단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710109328) | lumos0107 |
| [철회와 정정을 낱말로 읽다 넘치거나 모자람 (12/12~12/14, 2단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710111470) | lumos0107 |
| [LLM 세션 데모가 우리 정정 규칙으로는 「바로잡음」이 되지 않음 (12/12, 1단계 데모)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710113623) | lumos0107 |
| [데모 정답과 코드가 같이 틀릴 수 있음: 다른 방법으로 다시 계산해 대조 (12/13)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710117959) | lumos0107 |
| [늘 통과해서 아무것도 확인하지 못하던 시험 (12/13, 1~3단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710127829) | lumos0107 |
| [넓은 예외 처리가 코드 버그를 「처리 실패」로 덮음 (12/13, 1단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710130151) | lumos0107 |
| [이모지가 든 대화에서 명령이 출력하다 멈춤 (12/13, 1·4·5단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7674441857) | lgosoup |

## 4~5단계: 명제 계산, 의미 파악, Lean 검증

| 문제 | 올린 사람 |
|---|---|
| [데모는 다 맞았는데 규칙에는 구멍이 있었음 (12/12, 4단계 명제 계산)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645748626) | lgosoup |
| ["오류가 없으면 통과"로 읽어 틀린 결론이 검증 통과로 나갈 수 있었음 (12/12, 5단계 Lean 검증)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645748832) | lgosoup |
| [실제 모델 없이 요청 프롬프트를 시험해야 했음 (12/12, 5단계 의미 파악)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7645749023) | lgosoup |

## 6단계: 앱, MCP 서버, Skill, 디자인, 서버

| 문제 | 올린 사람 |
|---|---|
| [MCP 서버를 등록했는데 연결이 바로 끊김 (12/13, 6단계 MCP)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745326) | lgosoup |
| [앱에서 Claude Code가 같은 실수를 두 번 해 메시지가 보류됨 (12/13, 6단계 앱)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745556) | lgosoup |
| [내 PC에서는 되는데 npm으로 설치한 Claude Code에서는 지시문이 잘림 (12/13, 6단계 앱)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745768) | lgosoup |
| [피그마 MCP 호출 한도에 걸려 디자인이 멈춤 (12/13, 6단계 디자인)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7672745967) | lgosoup |
| [시간 초과로 버린 연결에 다음 검증을 넣어 90초 멈춤 (12/14, 6단계 Lean MCP)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7705291322) | lgosoup |
| [AI가 시험 통과로 끝났다고 본 코드에서 리뷰가 결함을 찾음 (12/15, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7734421656) | lgosoup |
| [점검하다 서버를 인터넷에 올리는 쪽으로 계획을 고침 (12/15, 6·7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7735650437) | lgosoup |
| [윈도우에서 묶은 코드의 줄바꿈 때문에 서버 설치 스크립트가 멈춤 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7844571807) | lgosoup |
| [올린 서버가 대화 DB를 서버에 저장하게 만듦 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7846916118) | lgosoup |
| [시험은 다 통과했는데 실제 Claude Code에서는 조건이 빠진 판정이 나옴 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869092449) | lgosoup |
| [코드를 고쳤는데 고치기 전 프로그램이 계속 돎 (12/19, 6단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869092587) | lgosoup |

## 7단계와 마감 주: 완성 기준, 실제 모델 확인

| 문제 | 올린 사람 |
|---|---|
| [완성 기준 7-1을 직접 맞대는 시험이 없음 (12/14, 7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7710134134) | lumos0107 |
| [실제 모델을 MCP 서버에 붙여 보니 조건이 빠진 판정이 나옴 (12/19, 1단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869056569) | lumos0107 |
| [새 대화 시험 첫 판이 저장된 식을 정답으로 써서 부정이 빠져도 통과함 (12/18, 7단계)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7869056766) | lumos0107 |

## 확장 기능: 비교 조건과 여러 사람을 가리키는 말

| 문제 | 올린 사람 |
|---|---|
| [「다 가면」을 몇 명 이상으로 저장할지 정할 수 없음 (12/19, 확장 기능)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7848194070) | lgosoup |
| [비교할 말을 늘리다가 금액 보류 안내 두 곳이 바뀜 (12/19, 확장 기능)](https://github.com/lumos0107/AI_Final_Project/issues/80#issuecomment-7848194382) | lgosoup |
