# psychopy-mate

Claude Code에 말로 부탁해서 PsychoPy 심리학 실험을 만들고, 모은 데이터를 분석하는 도구입니다. 코딩을 몰라도 쓸 수 있게, 결과물은 PsychoPy Builder에서 바로 열리는 파일로 나옵니다.

*A set of Claude Code skills for designing PsychoPy (Builder) experiments, checking them, and analysing the data. Documentation is in Korean.*

## 이런 걸 해 줍니다

| 하고 싶은 일 | 이렇게 말하면 됩니다 | 쓰이는 스킬 |
|---|---|---|
| 실험 만들기 | "스트룹 실험 만들어 줘. 색은 세 가지, 한 사람당 30번" | `experiment-builder` |
| 실험계획서 쓰기 | "이 설계로 실험계획서 만들어 줘" | `proposal-writer` |
| 제대로 도는지 확인 | "이 실험 돌아가는지 확인해 줘" | `psychopy-verifier` |
| 데이터 분석 | "data 폴더 결과 분석해 줘" | `result-analyzer` |
| 표와 그래프를 문서로 | "분석 결과를 워드 파일로 묶어 줘" | `report-packager` |

스킬 이름을 외울 필요는 없습니다. 하고 싶은 일을 쓰면 맞는 스킬이 불려 나옵니다.

## 준비물

- [PsychoPy](https://www.psychopy.org/download.html) 앱. Mac은 `brew install --cask psychopy`로도 설치됩니다.
- [Claude Code](https://claude.com/claude-code)
- Python 3 (분석과 문서 만들기에 씁니다)

Apple Silicon Mac에서 만들고 확인했습니다. Windows에서는 확인하지 못했고, 문서에 적힌 앱 경로와 한글 글꼴 이름을 바꿔야 합니다.

## 시작하기

```bash
git clone https://github.com/jaeho9338-code/psychopy-mate.git
cd psychopy-mate
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
claude
```

그다음 이렇게 말해 보세요.

> 화살표 방향을 맞히는 플랭커 실험을 만들고 싶어. 설계부터 같이 정하자.

Claude가 독립변수, 종속변수, 조건, 시행 수를 먼저 정리해서 물어보고, 맞춘 다음에 Builder 파일(`.psyexp`)과 조건표(csv)를 만듭니다. 조건표와 시간 값은 엑셀 같은 프로그램으로 직접 고칠 수 있습니다.

## 예시

### 실험 네 가지 (`references/`)

| 파일 | 어떤 실험인가 |
|---|---|
| `stroop_example.py`, `stroop_experiment.psyexp` | 두 조건의 반응시간을 비교하는 스트룹 |
| `go_nogo_example.py` | 눌러야 할 때와 참아야 할 때를 가르는 Go/No-Go |
| `survey_example.py` | 5점 척도 설문 |
| `reaction_time_example.py` | 가장 단순한 반응시간 |

`stroop_experiment.psyexp`는 `build_stroop_psyexp.py`로 만든 Builder 파일입니다. 나머지 `.py`는 PsychoPy Coder에서 열어 실행합니다.

### 분석 결과 (`examples/go_nogo_synthetic/`)

**컴퓨터로 만든 가짜 참가자 18명**의 Go/No-Go 데이터를 분석한 예시입니다. 실제 사람의 데이터는 이 저장소에 없습니다.

![가짜 참가자 18명의 적중률, 오경보율, 반응시간, 민감도 분포](examples/go_nogo_synthetic/distributions.png)

## 쓰기 전에 알아 둘 것

- **전체화면 실험은 사람이 직접 Run을 눌러 실행하세요.** 터미널에서 자동으로 띄웠다가 키가 전혀 안 먹어 Mac을 강제로 끈 적이 있습니다. 스킬에도 묻지 않고 실행하지 말라고 적어 뒀습니다.
- **통계와 해석은 직접 확인하세요.** 표본이 작거나 응답이 무작위로 보이면 알려 주도록 했지만, 최종 판단은 연구자의 몫입니다.
- **참가자 데이터는 올리지 마세요.** `data/` 폴더와 워드·엑셀 파일은 git에 안 들어가게 해 뒀습니다. Claude에게 분석을 맡기면 그 내용이 Claude로 전송되니, 이름이나 학번은 참가자 번호로 바꿔 두세요.
- 한글이 찌그러지거나, 맞게 눌렀는데 오답으로 기록되는 등 자주 겪는 문제는 [`references/psychopy_environment.md`](references/psychopy_environment.md)에 원인과 해결법을 적어 뒀습니다.

## 폴더

```
.claude/skills/   다섯 스킬
references/       예시 실험, PsychoPy에서 자주 겪는 문제와 해결법
examples/         가짜 데이터로 돌려 본 분석 예시
lib/              워드 문서와 Builder 파일을 만들 때 쓰는 코드
tests/            lib 테스트 (python -m pytest)
```

## 라이선스

[MIT](LICENSE). 자유롭게 쓰고 고치고 나눠도 됩니다.
