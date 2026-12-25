"""
Go/No-Go 과제 - 반응 억제를 재는 신호탐지형 실험의 예시
독립변수: 자극 유형(go/nogo). go가 75%라 누르는 습관이 생기고, nogo에서 참지 못한 실수를 잰다.
종속변수: 정반응의 반응시간, 오경보(nogo에 누름), 누락(go에 못 누름)

각 시행을 hit/miss/false_alarm/correct_rejection으로 기록한다.
반응은 event.getKeys()로 끊김 없이 받는다. waitKeys()는 그 전에 눌린 키를 지워서
빠른 반응을 놓친다(psychopy_environment.md 8번).
"""
from psychopy import visual, core, event, gui
import random
import csv
import os

# ===== 실험 파라미터 =====
n_go = 30
n_nogo = 10  # go:nogo = 3:1 - go 반응이 우세해지도록 만들어야 억제 실패(오경보)가 실제로 관찰된다
iti_sec = 0.6
stim_duration_sec = 0.5       # 자극이 화면에 떠 있는 시간
response_window_sec = 1.0     # 자극 제시 시작부터 반응을 받아주는 총 시간
response_key = "space"

# ===== 시행 목록 생성 =====
trials = [{"stim_type": "go"} for _ in range(n_go)] + [{"stim_type": "nogo"} for _ in range(n_nogo)]
random.shuffle(trials)

# ===== 참가자 정보 =====
exp_info = {"참가자ID": ""}
dlg = gui.DlgFromDict(exp_info, title="Go/No-Go 과제")
if not dlg.OK:
    core.quit()

# ===== 창/자극 준비 =====
win = visual.Window(fullscr=True, color="black", units="norm")
fixation = visual.TextStim(win, text="+", color="white", height=0.1)
go_stim = visual.Circle(win, radius=0.15, fillColor="green", lineColor="green")
nogo_stim = visual.Circle(win, radius=0.15, fillColor="red", lineColor="red")
guidance = visual.TextStim(
    win,
    text="초록 원: 스페이스바   빨간 원: 아무 것도 누르지 마세요",
    color="white",
    height=0.07,
    pos=(0, -0.7),
    font="Apple SD Gothic Neo",
)

# ===== 결과 저장 준비 =====
# -x 모드 등 실행 방식에 따라 CWD가 앱 번들 내부로 잡힐 수 있어
# 데이터 폴더는 이 스크립트 파일 위치를 기준으로 만든다.
script_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(script_dir, "data")
os.makedirs(data_dir, exist_ok=True)
filename = os.path.join(data_dir, f"{exp_info['참가자ID']}_go_nogo.csv")
data_file = open(filename, "w", newline="", encoding="utf-8-sig")
writer = csv.writer(data_file)
writer.writerow(["trial", "stim_type", "key_pressed", "rt", "outcome"])

clock = core.Clock()

for trial_num, trial in enumerate(trials):
    stim = go_stim if trial["stim_type"] == "go" else nogo_stim

    # 고정점(fixation)
    fixation.draw()
    guidance.draw()
    win.flip()
    core.wait(iti_sec)

    # 자극 제시: 처음 stim_duration_sec 동안 보이고 이후 반응 마감까지 화면은 비운다.
    # event.waitKeys()는 호출되는 순간 그 이전 키 입력 버퍼를 지워버려서(clearEvents=True가
    # 기본값), core.wait()로 자극을 보여주는 동안 눌린 키(가장 자연스러운, 빠른 반응)가
    # 그 직후 waitKeys() 호출에 지워지는 버그가 있었다 - 그래서 반응 창 전체를 event.getKeys()로
    # 끊김 없이 계속 폴링하도록 바꿨다(버퍼를 지우는 호출이 중간에 아예 없음).
    stim.draw()
    guidance.draw()
    win.flip()
    clock.reset()

    key_pressed, rt = None, None
    stim_visible = True
    while clock.getTime() < response_window_sec:
        if stim_visible and clock.getTime() >= stim_duration_sec:
            guidance.draw()
            win.flip()  # 자극 제거, 안내 문구는 계속 보이게
            stim_visible = False
        keys = event.getKeys(keyList=[response_key, "escape"], timeStamped=clock)
        if keys:
            key_pressed, rt = keys[0]
            break

    if key_pressed == "escape":
        break

    # 시행 결과 분류: go/nogo x 반응함/안함 조합
    responded = key_pressed == response_key
    if trial["stim_type"] == "go":
        outcome = "hit" if responded else "miss"
    else:
        outcome = "false_alarm" if responded else "correct_rejection"

    writer.writerow([trial_num, trial["stim_type"], key_pressed, rt, outcome])

data_file.close()
win.close()
core.quit()
