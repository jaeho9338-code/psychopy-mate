---
name: experiment-builder
description: 심리 실험 주제가 주어지면 독립/종속변수, 조건, 시행 구조부터 정하고 PsychoPy Builder(.psyexp) 실험까지 만들 때 쓴다. 새 주제가 나왔을 때 이걸로 시작한다.
---

# 실험 설계 + Builder 실험 만들기

결과물은 `.psyexp` + conditions csv(+ 필요하면 이미지)다. 새 `.py` 실험 스크립트는 짜지 않는다.

## 순서

1. **주제와 제약을 확정한다.** 지켜야 할 조건(반복 횟수, 참가자 수, 저장할 값)을 확인한다. 불명확하면 먼저 묻는다.
2. **설계를 먼저 적는다.** IV, DV, 조건, 시행 수(조건 행 × nReps), 무작위화, 타이밍, 반응 키. 분석 유형(비교형 / 신호탐지형 / 단일집단 기술형)도 이 단계에서 정한다. 사용자와 맞춘 다음에 만든다.
3. **`references/builder_core.md`를 읽는다.** 생성, 검증, 한글 표시 함정이 모두 정리되어 있다.
4. **만든다.**
   - 사용자가 만든 `.psyexp`가 있으면 그 파일을 최소한으로 수정한다. 사용자가 쓴 코드의 문법과 구조는 유지한다.
   - 새로 만들어야 하면 `psychopy.experiment` API로 생성 스크립트를 작성한다(예: `references/build_stroop_psyexp.py`).
     기본 설정과 안내/종료 화면은 `lib/psyexp_helpers.py`의 `new_experiment`, `add_text_page`를 쓴다.
   - 조건은 conditions csv로 분리한다. 열 이름이 곧 변수 이름이다.
   - 안내 화면과 종료 화면을 넣는다.
   - 키 매핑은 자극의 의미와 연결되게 정하고, 안내 문구에 적는다.
5. **검증한다.** flow 재로드 출력, 컴파일, `py_compile`까지 한다. 로직이 있는 code 컴포넌트는 가짜 입력으로 시뮬레이션한다. GUI 실행은 사용자 동의를 받은 뒤에만 한다.

## 점검 체크리스트

- 설계(IV/DV/조건/시행 수/분석 유형)를 사용자와 맞췄나.
- flow 순서를 재로드해서 출력해 봤나.
- 시행마다 바뀌는 파라미터가 set every repeat인가.
- `participant` 키, `runMode = 1`을 설정했나.
- 한글 텍스트에 wrapWidth와 font를 명시했나.
- 컴파일과 문법 검사를 통과했나. 실행 확인을 사람에게 넘겼나.
