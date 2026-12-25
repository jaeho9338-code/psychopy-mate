"""Builder(.psyexp) 생성 스크립트에서 반복되던 설정과 안내/종료 화면 코드.

PsychoPy 번들 환경에서만 import 된다:
    /Applications/PsychoPy.app/Contents/MacOS/PsychoPy -x <스크립트 절대경로>
"""
from psychopy import experiment


def new_experiment(name, units="height", color="white", fullscreen=False, size=(1024, 768)):
    """builder_core.md 기본값(participant 키, Running 모드)을 채운 Experiment."""
    exp = experiment.Experiment()
    exp.setExpName(name)
    s = exp.settings.params
    s["expName"].val = name
    s["Units"].val = units
    s["color"].val = color
    s["Full-screen window"].val = fullscreen
    s["Window size (pixels)"].val = list(size)
    s["runMode"].val = 1
    s["Experiment info"].val = {"participant": ""}
    return exp


def add_text_page(exp, name, text, pos, color="black", key="'space'", letter_height=0.05):
    """키를 누르면 넘어가는 텍스트 화면 루틴을 flow의 pos 위치에 넣는다."""
    comps = experiment.getAllComponents()
    r = experiment.routines.Routine(name, exp)
    exp.addRoutine(name, r)
    r.addComponent(comps["TextComponent"](
        exp, parentName=name, name=name + "_text", text=text, font="Apple SD Gothic Neo",
        color=color, pos=(0, 0), letterHeight=letter_height, wrapWidth=5,
        startVal=0.0, stopType="duration (s)", stopVal=""))
    r.addComponent(comps["KeyboardComponent"](
        exp, parentName=name, name=name + "_key", allowedKeys=key, store="last key",
        forceEndRoutine=True, startVal=0.0, stopType="duration (s)", stopVal=""))
    exp.flow.addRoutine(r, pos)
    return r


if __name__ == "__main__":
    # 자체 검사: 만든 뒤 저장, 재로드해서 설정과 flow 순서 확인
    import os, tempfile
    exp = new_experiment("selftest")
    add_text_page(exp, "instructions", "안내", 0)
    add_text_page(exp, "thanks", "끝", 1)
    path = os.path.join(tempfile.mkdtemp(), "selftest.psyexp")
    exp.saveToXML(path)
    back = experiment.Experiment()
    back.loadFromXML(path)
    assert [e.params["name"].val for e in back.flow] == ["instructions", "thanks"]
    assert back.settings.params["runMode"].val in (1, "1")
    assert "participant" in str(back.settings.params["Experiment info"].val)
    assert str(back.routines["instructions"].getComponentFromName("instructions_text").params["wrapWidth"].val) == "5"
    print("SELFTEST_OK")
