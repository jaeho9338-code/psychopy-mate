"""
스트룹(Stroop) 과제 - 조건을 비교하는 실험의 예시
독립변수: 일치성(congruent/incongruent)
종속변수: 반응시간(rt), 정확도(correct)

- 조건은 trialTypes.csv, 시간과 반복 횟수는 stroop_params.csv에서 읽는다. 코드를 안 고쳐도 된다.
- 한글 자극에는 wrapWidth를 쓰지 않고 폰트를 명시한다(psychopy_environment.md 6번).
- importConditions()가 숫자 열을 정수로 읽으므로 corrAns는 str()로 감싼다(같은 문서 10번).
- 응답이 없어 시간이 지난 시행도 오답으로 처리한다.
"""
from psychopy import visual, core, event, gui, data
import csv
import os

# ===== 실험 파라미터 =====
# 타이밍 값은 코드에 직접 적지 않고 stroop_params.csv에서 읽는다 - 사용자가 코드를 안
# 건드리고 스프레드시트로 직접 값을 바꿀 수 있게 하기 위함.
script_dir = os.path.dirname(os.path.abspath(__file__))
params_path = os.path.join(script_dir, "stroop_params.csv")
with open(params_path, newline="", encoding="utf-8-sig") as f:
    params = {row["param"]: float(row["value"]) for row in csv.DictReader(f)}
iti_sec = params["iti_sec"]
stim_duration_sec = params["stim_duration_sec"]
n_reps = int(params["n_reps"])
feedback_duration_sec = params["feedback_duration_sec"]
allowed_keys = ["1", "2", "3", "escape"]

# ===== 조건 파일 로드 =====
# 조건(단어/잉크색/정답키/일치여부)을 코드에 하드코딩하지 않고 trialTypes.csv에서 읽는다.
# 열: text(단어), letterColor(잉크색,
# PsychoPy 색상명), corrAns(정답 숫자키), congruent(1=일치/0=불일치).
conditions_path = os.path.join(script_dir, "trialTypes.csv")
trial_list = data.importConditions(conditions_path)

# ===== 참가자 정보 =====
exp_info = {"참가자ID": ""}
dlg = gui.DlgFromDict(exp_info, title="스트룹 과제")
if not dlg.OK:
    core.quit()

# ===== 창/자극 준비 =====
win = visual.Window(fullscr=True, color="black", units="norm")
fixation = visual.TextStim(win, text="+", color="white", height=0.1)
guidance = visual.TextStim(
    win,
    text="잉크색 기준 — 빨강:1 초록:2 파랑:3",
    color="white",
    height=0.07,
    pos=(0, -0.7),
    font="Apple SD Gothic Neo",
)
instructions = visual.TextStim(
    win,
    text=(
        "글자의 '뜻'이 아니라 글자의 '색'에 해당하는 숫자키를 누르세요.\n\n"
        "빨강 → 1     초록 → 2     파랑 → 3\n\n"
        "준비되면 아무 키나 누르세요."
    ),
    color="white",
    height=0.08,
    font="Apple SD Gothic Neo",
)
thank_you = visual.TextStim(
    win, text="수고하셨습니다.\n종료하려면 아무 키나 누르세요.",
    color="white", height=0.08, font="Apple SD Gothic Neo",
)
feedback_stim = visual.TextStim(
    win, text="", color="white", height=0.12, font="Apple SD Gothic Neo",
)  # 매 시행 끝에 text만 바꿔서 재사용 - 정답/오답 둘 다 짧은 텍스트라 wrapWidth 불필요

# ===== 결과 저장 준비 =====
# -x 모드 등 실행 방식에 따라 CWD가 앱 번들 내부로 잡힐 수 있어
# 데이터 폴더는 이 스크립트 파일 위치를 기준으로 만든다.
data_dir = os.path.join(script_dir, "data")
os.makedirs(data_dir, exist_ok=True)
filename = os.path.join(data_dir, f"{exp_info['참가자ID']}_stroop.csv")
data_file = open(filename, "w", newline="", encoding="utf-8-sig")
writer = csv.writer(data_file)
writer.writerow(["trial", "word", "ink_color_name", "congruency", "key_pressed", "correct", "rt"])

clock = core.Clock()

# ===== 안내 화면 =====
instructions.draw()
win.flip()
event.waitKeys()  # 안내 화면은 반응시간을 재지 않으므로 여기서 waitKeys를 써도 안전함

# ===== 시행 루프 =====
# data.TrialHandler가 trialTypes.csv 기준으로 매 반복(loop)마다 한 줄씩 무작위로 꺼내준다.
# n_reps는 trialTypes.csv 전체를 몇 바퀴 반복할지(params 파일에서 읽음) - 시행 수를 늘리고
# 싶으면 코드가 아니라 stroop_params.csv의 n_reps 값만 바꾸면 된다.
trials = data.TrialHandler(trial_list, nReps=n_reps, method="random")

for trial_num, trial in enumerate(trials):
    # importConditions()가 내부적으로 pandas.read_csv()를 써서, 숫자처럼 보이는 컬럼(corrAns가
    # "1"/"2"/"3"인 경우)을 자동으로 정수형으로 읽어버린다. event.getKeys()가 돌려주는
    # key_pressed는 항상 문자열이라 str()로 안 맞춰주면 "1" == 1 비교가 늘 False가 된다
    # (실제로 겪음 - 30시행 전부 correct=False로 잘못 기록됨, psychopy_environment.md 참고).
    correct_key = str(trial["corrAns"])
    congruency = "congruent" if str(trial["congruent"]) == "1" else "incongruent"
    stim = visual.TextStim(
        win, text=trial["text"], color=trial["letterColor"], height=0.15,
        font="Apple SD Gothic Neo",
    )  # 2글자 고정이라 wrapWidth 불필요(원인 불명 렌더링 문제만 유발했음) - 그냥 안 씀

    # 고정점(fixation)
    fixation.draw()
    win.flip()
    core.wait(iti_sec)

    # 자극 제시 + 반응시간 측정
    # core.wait()로 자극을 잠깐 보여준 다음 event.waitKeys()를 부르면 그 사이 눌린 키가
    # clearEvents=True 기본값 때문에 지워진다(psychopy_environment.md 8번 항목) - 그래서
    # 자극 제시 시작 시점부터 반응 마감까지를 event.getKeys()로 끊김 없이 폴링한다.
    stim.draw()
    guidance.draw()
    win.flip()
    clock.reset()
    event.clearEvents()

    key_pressed, rt, correct = None, None, False
    while clock.getTime() < stim_duration_sec:
        keys = event.getKeys(keyList=allowed_keys, timeStamped=clock)
        if keys:
            key_pressed, rt = keys[0]
            break

    if key_pressed == "escape":
        break
    if key_pressed is not None:
        correct = (key_pressed == correct_key)

    writer.writerow([
        trial_num, trial["text"], trial["letterColor"], congruency,
        key_pressed, correct, rt,
    ])

    # ===== 정답/오답 피드백 =====
    # 응답이 없어 시간 초과된 경우도 correct=False라 "틀렸습니다"로 나온다 - 의도한 동작.
    feedback_stim.text = "맞았습니다" if correct else "틀렸습니다"
    feedback_stim.draw()
    win.flip()
    core.wait(feedback_duration_sec)

# ===== 종료 화면 =====
thank_you.draw()
win.flip()
event.waitKeys()

data_file.close()
win.close()
core.quit()
