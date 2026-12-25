"""
자기보고식 설문(5점 척도) - 비교할 조건이 없는 기술형 실험의 예시
종속변수: 문항별 응답(1~5)과 응답시간

한글 문항에는 wrapWidth를 쓰지 않고 폰트를 명시한다(psychopy_environment.md 6번).
"""
from psychopy import visual, core, event, gui
import csv
import os

items = [
    "오늘 기분이 좋다",
    "오늘 집중이 잘 된다",
    "오늘 피곤하다",
    "오늘 스트레스를 받는다",
    "오늘 의욕이 있다",
]

# ===== 참가자 정보 =====
exp_info = {"참가자ID": ""}
dlg = gui.DlgFromDict(exp_info, title="기분 상태 설문")
if not dlg.OK:
    core.quit()

# ===== 창/자극 준비 =====
win = visual.Window(fullscr=True, color="black", units="norm")
instruction = visual.TextStim(
    win,
    text="1(전혀 아니다) ~ 5(매우 그렇다) 중 숫자키로 응답하세요",
    color="white",
    height=0.08,
    pos=(0, -0.6),
    font="Apple SD Gothic Neo",
)

# ===== 결과 저장 준비 =====
script_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(script_dir, "data")
os.makedirs(data_dir, exist_ok=True)
filename = os.path.join(data_dir, f"{exp_info['참가자ID']}_survey.csv")
data_file = open(filename, "w", newline="", encoding="utf-8-sig")
writer = csv.writer(data_file)
writer.writerow(["item_num", "item_text", "response", "rt"])

clock = core.Clock()

for item_num, item_text in enumerate(items):
    stim = visual.TextStim(win, text=item_text, color="white", height=0.12, font="Apple SD Gothic Neo")
    stim.draw()
    instruction.draw()
    win.flip()
    clock.reset()

    keys = event.waitKeys(keyList=["1", "2", "3", "4", "5", "escape"], timeStamped=clock)
    key_pressed, rt = keys[0]

    if key_pressed == "escape":
        break

    writer.writerow([item_num, item_text, key_pressed, rt])

data_file.close()
win.close()
core.quit()
