"""
반응시간(Reaction Time) 과제
가장 단순한 구조의 예시: 참가자 정보 입력, 고정점, 자극, 키 입력, CSV 저장
"""
from psychopy import visual, core, event, gui
import random
import csv
import os

# ===== 실험 파라미터 =====
n_trials = 10
iti_sec = 1.0
stim_duration_sec = 2.0
response_key = "space"

# ===== 참가자 정보 =====
exp_info = {"참가자ID": ""}
dlg = gui.DlgFromDict(exp_info, title="반응시간 과제")
if not dlg.OK:
    core.quit()

# ===== 창/자극 준비 =====
win = visual.Window(fullscr=True, color="black", units="norm")
fixation = visual.TextStim(win, text="+", color="white", height=0.1)
stim = visual.TextStim(win, text="●", color="white", height=0.2)

# ===== 결과 저장 준비 =====
# 실행 방식(터미널/더블클릭/Runner)에 따라 현재 작업 디렉토리가 달라질 수 있어
# 데이터 폴더는 이 스크립트 파일 위치를 기준으로 만든다.
script_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(script_dir, "data")
os.makedirs(data_dir, exist_ok=True)
filename = os.path.join(data_dir, f"{exp_info['참가자ID']}_reaction_time.csv")
data_file = open(filename, "w", newline="", encoding="utf-8-sig")
writer = csv.writer(data_file)
writer.writerow(["trial", "rt", "key_pressed"])

clock = core.Clock()

# ===== 시행 순서 무작위화 =====
trial_order = list(range(n_trials))
random.shuffle(trial_order)

for trial_num in trial_order:
    # 고정점(fixation)
    fixation.draw()
    win.flip()
    core.wait(iti_sec)

    # 자극 제시 + 반응시간 측정
    stim.draw()
    win.flip()
    clock.reset()

    keys = event.waitKeys(
        maxWait=stim_duration_sec,
        keyList=[response_key, "escape"],
        timeStamped=clock,
    )

    if keys is None:
        rt, key_pressed = None, None
    else:
        key_pressed, rt = keys[0]
        if key_pressed == "escape":
            break

    writer.writerow([trial_num, rt, key_pressed])

data_file.close()
win.close()
core.quit()