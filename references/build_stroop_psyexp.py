import sys, os, csv
from psychopy import experiment

script_dir = os.path.dirname(os.path.abspath(__file__))
params_path = os.path.join(script_dir, "stroop_params.csv")
with open(params_path, newline="", encoding="utf-8-sig") as f:
    params = {row["param"]: float(row["value"]) for row in csv.DictReader(f)}
iti_sec = params["iti_sec"]
stim_dur = params["stim_duration_sec"]
n_reps = int(params["n_reps"])
feedback_dur = params["feedback_duration_sec"]
trial_end = iti_sec + stim_dur

exp = experiment.Experiment()
exp.setExpName("stroop")
exp.settings.params["expName"].val = "stroop"
exp.settings.params["Full-screen window"].val = True
exp.settings.params["Units"].val = "norm"
exp.settings.params["color"].val = "black"
exp.settings.params["Enable Escape"].val = True
# runMode 기본값 0 = Piloting, 1 = Running (allowedLabels로 실제 확인함) - 기본값
# 그대로 두면 Builder가 Piloting 모드로 열려서(자극이 이상하게 나오는 등 실제 실행과 달랐음)
# 명시적으로 Running으로 맞춘다.
exp.settings.params["runMode"].val = 1
exp.settings.params["Experiment info"].val = {"participant": ""}
# Builder가 자동 생성하는 setupData()는 expInfo['participant']를 파일명에 그대로 쓴다 -
# "참가자ID" 같은 임의 키를 쓰면 그 키가 없다며 KeyError('participant')로 죽는다(실제로 Run
# 해서 발견함). 그래서 Coder 스크립트처럼 한글 키를 쓰지 않고 Builder 표준 키
# 이름 그대로 쓴다.
exp.settings.params["Save wide csv file"].val = True

comps = experiment.getAllComponents()
TextComponent = comps["TextComponent"]
KeyboardComponent = comps["KeyboardComponent"]

# ===== 1. instructions 루틴 =====
instr_routine = experiment.routines.Routine("instructions", exp)
exp.addRoutine("instructions", instr_routine)
exp.flow.addRoutine(instr_routine, 0)

instr_text = TextComponent(
    exp, parentName="instructions", name="instr_text",
    text=(
        "글자의 '뜻'이 아니라 글자의 '색'에 해당하는 숫자키를 누르세요.\n\n"
        "빨강 -> 1     초록 -> 2     파랑 -> 3\n\n"
        "준비되면 아무 키나 누르세요."
    ),
    font="Apple SD Gothic Neo", color="white", pos=(0, 0), letterHeight=0.08,
    startVal=0.0, stopType="duration (s)", stopVal="",
)
instr_routine.addComponent(instr_text)

instr_key = KeyboardComponent(
    exp, parentName="instructions", name="instr_key",
    allowedKeys="", store="last key", forceEndRoutine=True,
    startVal=0.0, stopType="duration (s)", stopVal="",
)
instr_routine.addComponent(instr_key)

# ===== 2. trial 루틴 =====
trial_routine = experiment.routines.Routine("trial", exp)
exp.addRoutine("trial", trial_routine)

fixation = TextComponent(
    exp, parentName="trial", name="fixation",
    text="+", color="white", pos=(0, 0), letterHeight=0.1,
    startVal=0.0, stopType="duration (s)", stopVal=iti_sec,
)
trial_routine.addComponent(fixation)

stim = TextComponent(
    exp, parentName="trial", name="stim",
    text="$text", font="Apple SD Gothic Neo", color="$letterColor", pos=(0, 0), letterHeight=0.15,
    startVal=iti_sec, stopType="duration (s)", stopVal=stim_dur,
)
# text/color는 trialTypes.csv 조건에 따라 매 시행 바뀌어야 하므로 "set every repeat"로 지정.
# 기본값은 "constant"라 안 바꾸면 첫 시행 값이 고정된 채 안 바뀐다(round-trip 검증 중 실제로 발견한 경고).
stim.params["text"].updates = "set every repeat"
stim.params["color"].updates = "set every repeat"
trial_routine.addComponent(stim)

guidance = TextComponent(
    exp, parentName="trial", name="guidance",
    text="잉크색 기준 -- 빨강:1 초록:2 파랑:3",
    font="Apple SD Gothic Neo", color="white", pos=(0, -0.7), letterHeight=0.07,
    startVal=iti_sec, stopType="duration (s)", stopVal=stim_dur,
)
trial_routine.addComponent(guidance)

key_resp = KeyboardComponent(
    exp, parentName="trial", name="key_resp",
    allowedKeys="'1','2','3'", store="last key", forceEndRoutine=True,
    storeCorrect=True, correctAns="$corrAns",
    startVal=iti_sec, stopType="duration (s)", stopVal=stim_dur,
)
trial_routine.addComponent(key_resp)

# ===== 3. feedback 루틴 (매 시행 끝에 정답/오답을 짧게 보여줌) =====
# key_resp가 storeCorrect=True라 맞으면 key_resp.corr=1, 틀리면 0을 기록한다(psychopy
# keyboard 컴포넌트 codegen 소스로 직접 확인함).
feedback_routine = experiment.routines.Routine("feedback", exp)
exp.addRoutine("feedback", feedback_routine)

feedback_text = TextComponent(
    exp, parentName="feedback", name="feedback_text",
    text="$('맞았습니다' if key_resp.corr else '틀렸습니다')",
    font="Apple SD Gothic Neo", color="white", pos=(0, 0), letterHeight=0.12,
    startVal=0.0, stopType="duration (s)", stopVal=feedback_dur,
)
feedback_text.params["text"].updates = "set every repeat"
feedback_routine.addComponent(feedback_text)

# ===== 4. trials 루프 (trialTypes.csv 기준, trial+feedback 둘 다 감싼다) =====
trials_loop = experiment.loops.TrialHandler(
    exp, name="trials", loopType="random", nReps=n_reps,
    conditionsFile="trialTypes.csv",
)
exp.flow.addLoop(trials_loop, startPos=1, endPos=2)  # [instr] -> [instr, initiator, terminator]
exp.flow.addRoutine(trial_routine, 2)                 # -> [instr, initiator, trial, terminator]
exp.flow.addRoutine(feedback_routine, 3)               # -> [instr, initiator, trial, feedback, terminator]

# ===== 5. thanks 루틴 =====
thanks_routine = experiment.routines.Routine("thanks", exp)
exp.addRoutine("thanks", thanks_routine)
exp.flow.addRoutine(thanks_routine, 5)

thanks_text = TextComponent(
    exp, parentName="thanks", name="thanks_text",
    text="수고하셨습니다.\n종료하려면 아무 키나 누르세요.",
    font="Apple SD Gothic Neo", color="white", pos=(0, 0), letterHeight=0.08,
    startVal=0.0, stopType="duration (s)", stopVal="",
)
thanks_routine.addComponent(thanks_text)

thanks_key = KeyboardComponent(
    exp, parentName="thanks", name="thanks_key",
    allowedKeys="", store="last key", forceEndRoutine=True,
    startVal=0.0, stopType="duration (s)", stopVal="",
)
thanks_routine.addComponent(thanks_key)

out_path = os.path.join(script_dir, "stroop_experiment.psyexp")
exp.saveToXML(out_path)
print("저장 완료:", out_path, file=sys.stderr)
