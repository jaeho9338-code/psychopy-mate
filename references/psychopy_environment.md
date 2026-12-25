# PsychoPy 실행 환경 (실제로 겪은 것)

이 문서는 Apple Silicon Mac(한국어 시스템)에서 PsychoPy를 실제로 돌리면서 겪은 문제와
해결법을 정리한 것이다. 추측이 아니라 실제로 재현하고 고친 것만 적는다.

## 1. 설치 경로

- `pip install psychopy` — 구조적으로 깨져 있다. 의존성 `pypi-search`가 PyPI에서 사라져서 어떤
  버전을 시도해도 실패한다.
- `conda install -c conda-forge psychopy` — 설치는 되지만 numpy/pyglet/wxPython/pyobjc 버전이
  줄줄이 안 맞고 누락 패키지도 여럿 나온다. 하나씩 고쳐도 새 충돌이 계속 나와서 포기했다.
- **유일하게 안정적인 경로**: `brew install --cask psychopy` → `/Applications/PsychoPy.app`.
  공식 팀이 의존성을 맞춰 번들한 Standalone 앱이라 안정적이다.

## 2. 로케일 크래시 (한국어 macOS)

Standalone 앱이 실행 즉시 "launch error, visit website or terminate" 창과 함께 죽는 문제가 있었다.
`~/.psychopy3/last_app_load.log`에서 실제 원인 확인:

```
wx._core.wxAssertionError: C++ assertion "lang == wxLANGUAGE_DEFAULT" failed
... in IsAvailable(): No info for a valid language?
```

원인: 앱이 macOS 시스템 로케일(한국어)을 읽어 `wx.Locale.GetSystemLanguage()`로 넘기는데, 앱에
번들된 wxWidgets 4.3.1이 그 값을 못 알아듣고 assertion으로 죽는다. `LANG`/`LC_ALL` 환경변수로는
안 고쳐진다(이 앱은 macOS 네이티브 로케일 API를 쓰지, POSIX 환경변수를 안 본다).

**수정** (한 번 써 두면 계속 유효함): `~/.psychopy3/userPrefs.cfg`에

```
[app]
    locale = en_US
```

를 미리 써두면, PsychoPy 자신의 로케일 설정을 먼저 읽어서 문제의 시스템-로케일-감지 경로를 아예
타지 않는다.

## 3. 헤드리스/CLI 실행 검증

GUI를 열지 않고 스크립트를 직접 실행해서 검증하려면:

```
/Applications/PsychoPy.app/Contents/MacOS/PsychoPy -x /path/to/script.py
```

PsychoPy 공식 CLI 플래그(`--direct`/`-x`)다. `core.shellCall([sys.executable, targetScript])`로
스크립트를 서브프로세스로 돌리고 stderr를 그대로 출력한다. GUI 창(Coder/Builder)은 안 뜬다.

## 4. CWD 함정 (실제로 걸렸던 버그)

`-x`로 실행하면 자식 프로세스의 작업 디렉토리가 `/Applications/PsychoPy.app/Contents/Resources`
(서명된 앱 번들 내부)로 고정된다. 직접 확인:

```python
import os
print(os.getcwd())  # /Applications/PsychoPy.app/Contents/Resources
```

그래서 스크립트가 상대경로로 폴더를 만들면(`os.makedirs("data")`) 서명된 번들 안에 쓰려다가
`PermissionError: [Errno 1] Operation not permitted`가 난다. 셸의 cwd나 스크립트 자신의 위치가
아니다.

**모든 생성 스크립트가 따라야 할 패턴**:

```python
script_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(script_dir, "data")
os.makedirs(data_dir, exist_ok=True)
```

## 5. `-x` 모드 대화상자 불안정 (무인 실행의 한계)

`gui.DlgFromDict()`(참가자 정보 입력창)은 `-x` 모드에서 신뢰할 수 없다. `-x`는 `core.shellCall`로
스크립트를 서브프로세스로 돌리는 방식이라, 정식 GUI 앱을 켰을 때와 달리 완전한 wx 이벤트루프 없이
대화상자를 처리하는 것으로 보인다. 실제로 겪은 것 (같은 `reaction_time_example.py`를
사람 개입 없이 반복 실행):

- 어떤 실행은 대화상자를 정상 통과하고 창도 뜨지만, 아무도 키를 안 눌렀는데 도중에 escape가 눌린 것처럼
  시행이 예상보다 훨씬 일찍 끝남 (10시행 중 1개만 기록되고 종료).
- 다른 실행(스트룹 예시)은 대화상자 단계에서 아예 창 생성까지도 못 가고 끝남 (CSV 자체가 안 생김).
- **같은 스크립트를 사람이 PsychoPy Coder에서 직접 열어 참가자ID를 입력하고 실행하면 정상 작동한다**
  (고정점·자극이 반복되고, 사용자가 직접 esc를 눌러야 멈춤). 즉 스크립트 자체는 멀쩡하고, 문제는
  `-x` 무인 실행이라는 검증 방식 쪽에 있다.

**결론**: `-x` 결과가 시행 수보다 훨씬 적게 끝나거나 CSV가 아예 안 생겨도, 곧바로 "생성된 코드가
잘못됐다"고 판단하지 않는다. 먼저 사람이 직접 Coder에서 열어 참가자ID를 입력하고 눌러보는 방식으로
한 번 더 확인한다 — 이게 더 신뢰할 수 있는 검증이다. `-x`는 문법·경로 오류처럼 빠르게 걸러낼 수 있는
것에는 여전히 유용하지만, 대화상자를 포함한 전체 흐름의 최종 확인은 사람이 직접 하는 쪽을 우선한다.

## 6. 한글 폰트 (두 군데서 따로 겪음)

- **matplotlib 그래프**: 한글 라벨이 빈 네모(tofu)로 깨진다. `plt.rcParams["font.family"] = "AppleGothic"`을
  그래프 그리기 전에 설정해야 한다 (4번 항목에도 적어둠).
- **PsychoPy TextStim**: 한글 자극이 화면에서 잘리거나 찌그러져 보일 수 있다. 원인은 글자 `height`가
  커서가 아니라 `wrapWidth`로 텍스트가 들어갈 영역을 과도하게 좁게 잡아서였다 - 스페이스 없는 짧은
  한글 단어에 `wrapWidth`를 씌우면 이상하게 찌그러지는 것으로 보임(정확한 내부 원인은 못 찾음).
  실제로 겪음: `references/stroop_example.py`에 height=0.2, wrapWidth=1.8로 처음 짰다가 잘림
  발견 → height=0.12로 낮추고 wrapWidth는 유지한 채 `boundingBox` 수치(창 폭 대비 훨씬 작음)만
  보고 "안 잘린다"고 결론 냈는데, 실제로 사람이 보니 여전히 잘리고 찌그러져 있었다.
  `boundingBox`는 레이아웃이 계산한 기하학적 경계일 뿐, wrapWidth 때문에 그 안에서 글리프가 실제로
  멀쩡하게 그려지는지는 안 알려준다. 최종 해결: 줄바꿈이 필요 없는 짧고 고정된 텍스트에는
  `wrapWidth`를 아예 안 쓰고, 폰트도 명시적으로 `font="Apple SD Gothic Neo"`처럼 지정.
  **결론: 이런 렌더링 문제는 수치 계산으로 대신 검증했다고 하지 말고, 반드시 사람이 실제 화면을
  보고 확인해야 한다.**
  두 자극 다른 문제지만 근본 원인은 같다 - 한글은 폰트/크기 기본값을 그대로 못 믿는다.
- **Builder(.psyexp)에서도 같은 문제가 재발함.**
  `wrapWidth`를 비워두면(빈 문자열) Coder처럼 "안 씀"이 되는 게 아니라, PsychoPy가
  `units`별 기본값을 채운다 - `psychopy/visual/text.py`의 `defaultWrapWidth` 딕셔너리 기준
  `norm`/`height`는 `1`, `pix`는 `500`이다. 이 실험은 `Units='height'`인데 기본값 `1`이 실제
  화면 폭보다 좁아서 짧은 한글 단어("빨강" 등)가 다시 찌그러졌다. **해결: `wrapWidth`를 비워두지
  말고 넉넉한 값(예: `5`)으로 명시적으로 채운다** - Coder에서는 "아예 안 쓴다"가 해결책이었지만
  Builder는 빈 값이 곧 좁은 기본값으로 채워지므로 "일부러 크게 채운다"가 이 경우의 해결책이다.

## 7. 무인(-x) 실행에서 원인불명 키 입력이 잡히는 경우 (설문 예시에서도 재현)

`references/stroop_example.py`뿐 아니라 `references/survey_example.py`를 완전히 사람 없이 자동 실행했을
때도, 일부 시행에서 실제 있을 법한 키값(rt까지 그럴듯한 값)이 잡혔다. 5번 항목의 대화상자 문제와는
별개로, `-x` 무인 실행 자체가 가끔 정체불명의 키 입력을 만들어내는 것으로 보인다. 원인은 못 찾음 (계속
캐는 건 투자 대비 실익이 낮다고 판단해 중단). **그래서 `-x` 자동 실행 결과의 응답 값 자체는 신뢰하지
않는다 - CSV가 만들어지는지, 컬럼이 맞는지 같은 구조 확인 용도로만 쓰고, 실제 반응 데이터로 뭔가
분석하려면 반드시 사람이 실제로 앉아서 실행한 결과여야 한다.**

## 8. `event.waitKeys()`가 이전 키 입력을 지워버리는 문제 (실제로 반응을 통째로 놓친 버그)

`event.waitKeys()`는 호출되는 순간 `clearEvents=True`가 기본값이라 **그 이전에 눌린 키 입력
버퍼를 지우고 나서야** 감지를 시작한다(PsychoPy 소스 `event.py`의 `waitKeys()` 구현 직접 확인함).

`references/go_nogo_example.py`에서 실제로 겪음: 자극을 `core.wait(stim_duration_sec)`로 잠깐
보여준 다음 `event.waitKeys()`로 반응을 받는 구조였는데, 자극을 보자마자 누른(가장 자연스럽고 빠른)
반응이 `core.wait()` 동안에는 버퍼에 쌓이지만 그 직후 `waitKeys()` 호출이 그 버퍼를 지워버려서
사라졌다. 참가자는 분명히 확실하게 눌렀는데 적중률이 10%(30개 중 3개)로 나와서 발견함 - 참가자
문제가 아니라 코드 버그였다.

**해결**: 자극 제시부터 반응 마감까지 시간 구간 전체를, `core.wait()` + `event.waitKeys()`로
나누지 말고 `event.getKeys()`로 끊김 없이 계속 폴링한다(중간에 버퍼를 지우는 호출이 아예 없게).
`event.getKeys()`는 `clearEvents`가 없고 그때까지 쌓인 키를 그대로 반환한다.

**교훈**: "자극을 짧게 보여준 다음 반응을 기다린다"는 구조를 짤 때는 항상 이 함정을 의심한다.
`waitKeys()`를 쓰려면 자극 제시 *이전*이 아니라 반응을 받기 시작하는 바로 그 순간부터 호출해야
하고, 그 사이에 `core.wait()`처럼 키 입력을 못 받는 블로킹 구간을 두면 안 된다.

## 9. 최종 확인은 사람이 한다

창, 키 입력, 저장된 CSV는 사람이 Builder나 Coder에서 직접 Run을 눌러 확인한다. 콘솔에 pyglet의
`IndexError: string index out of range`가 보일 수 있는데, 한글 입력기 관련 메시지이고 실행에는 영향이 없다.

## 10. `importConditions()`가 숫자처럼 보이는 컬럼을 자동으로 숫자형으로 읽어버리는 문제

`data.importConditions()`는 내부적으로 `pandas.read_csv()`를 쓴다(`psychopy/data/utils.py`
소스 직접 확인함). conditions csv의 어떤 컬럼 값이 전부 숫자처럼 보이면(`"1"`, `"2"`, `"3"` 등)
pandas가 그 컬럼을 자동으로 정수형(`int64`)으로 읽는다 - 문자열 그대로 남지 않는다.

`references/stroop_example.py`에서 실제로 겪음: 색-키 매핑을 방향키(`"left"`/`"down"`/`"right"`,
문자라 안 바뀜)에서 숫자키(`"1"`/`"2"`/`"3"`)로 바꾼 뒤, `trial["corrAns"]`가 정수 `1`이
됐는데 `event.getKeys()`가 돌려주는 `key_pressed`는 항상 문자열이라 `key_pressed == correct_key`
비교(`"1" == 1`)가 항상 `False`가 됐다. 그 결과 참가자가 전부 맞게 눌렀는데도 30시행 전부
`correct=False`로 잘못 기록됨 (사람이 실제로 실행해서 CSV로 발견).

**결론**: conditions 파일의 어떤 컬럼이든 숫자로 보이는 값이 들어 있으면, `importConditions()`로
읽은 뒤 그 값을 키 입력이나 다른 문자열과 비교하기 전에 `str()`로 감싼다. 이 프로젝트는 이미
`congruent`(1/0) 컬럼에는 이 처리를 해뒀었는데, `corrAns`를 나중에 숫자로 바꾸면서 똑같은 처리를
빼먹어서 재발했다 - 새 컬럼을 추가하거나 기존 컬럼 값을 문자→숫자로 바꿀 때마다 이 함정을 의심한다.

## 11. `.psyexp`(Builder) 파일을 코드로 생성하기

Coder가 아니라 Builder(GUI)를 쓰는 경우, `psychopy.experiment` 모듈로 `.psyexp`
파일을 직접(XML을 손으로 안 쓰고) 만들 수 있다 - `psychopy/experiment/`에 `Experiment`,
`routines.Routine`, `loops.TrialHandler`, `getAllComponents()`(TextComponent, KeyboardComponent
등) 클래스가 있고, `exp.saveToXML(path)`로 저장하면 Builder가 그대로 연다. 예시:
`references/build_stroop_psyexp.py` (`references/stroop_experiment.psyexp`를 만듦).

**실행 방법**: 이 모듈은 앱이 설정해주는 환경(PYTHONHOME 등) 없이는 못 돈다 - 번들 파이썬을
직접 실행하면(`/Applications/PsychoPy.app/Contents/MacOS/python script.py`) 곧바로
`Fatal Python error: init_fs_encoding`로 죽는다. 반드시 일반 실험 스크립트처럼
`/Applications/PsychoPy.app/Contents/MacOS/PsychoPy -x script.py`로 돌려야 한다.

**실제로 걸렸던 함정 두 가지**:

1. **Flow 삽입 순서.** `exp.flow.addRoutine(routine, pos)`와 `exp.flow.addLoop(loop, startPos,
   endPos)`는 내부적으로 파이썬 리스트의 `insert(pos, obj)`를 그대로 쓴다 - "이 루틴이 루프
   안에 들어가야 한다"는 의미론적 배치가 아니라, 호출 순서대로 그 인덱스에 끼워 넣는 것뿐이다.
   `addLoop`를 먼저 부르고 안에 들어갈 루틴을 나중에 `addRoutine`으로 추가할 때 인덱스를 잘못
   잡으면(예: 소수점으로 대충 맞추기) 루틴이 루프 밖으로 빠지고 엉뚱한 루틴이 루프 안에 들어간다
   - 실제로 이렇게 만들었다가 `trial` 루틴이 루프 밖에, `thanks` 루틴이 루프 안에 들어가 있는
     것을 `loadFromXML()`로 재로드해서 flow를 눈으로 찍어보고 발견했다. 매 호출마다
     리스트가 밀리는 것을 손으로 계산해서 정수 인덱스를 정확히 써야 한다.
2. **`updates` 값 명시.** conditions 파일의 컬럼을 참조하는 `$text`, `$letterColor`처럼
   시행마다 바뀌어야 하는 파라미터는 `param.updates`를 `"set every repeat"`로 직접 설정해야
   한다 - 기본값은 `"constant"`라 안 바꾸면 시행이 넘어가도 화면에 첫 시행 값이 고정된 채로
   나온다. 저장할 때 "Dynamic code seems intended but updating is 'constant'" 경고가 뜨는 게
   신호다.

**둘 다 `saveToXML()` 직후 `exp.integrityCheck()`가 안 잡아준다** - flow 순서 오류도 `None`을
반환했다. 저장만 하고 끝내지 말고, `loadFromXML()`로 다시 읽어서 `exp.flow`를 실제로 출력해
순서를 눈으로 확인하고, 최종적으로는 Builder 앱에서 직접 열어 Routine/Loop 배치가 의도대로
보이는지 사람이 확인해야 한다.

**세 번째 함정(Run까지 해봐야 나옴)**: `Experiment info`(참가자 정보 입력창) 딕셔너리의 키를
`"참가자ID"`처럼 임의로 지으면 안 된다. Builder가 자동 생성하는 실행 스크립트의 `setupData()`가
`expInfo['participant']`를 그대로 파일명에 써서 - 이 키가 실제로 존재하지 않으면
`KeyError: 'participant'`로 즉시 죽는다. 사람이 실제로 Run 버튼을 눌러야 나오는 에러라
`integrityCheck()`나 `loadFromXML()` 재검증으로는 못 잡았다. **`Experiment info`
딕셔너리에는 반드시 `"participant"` 키를 그대로 포함시킨다** - Coder 스크립트처럼 한글 키를
쓰지 않는다.

**네 번째 함정: `runMode` 기본값이 Piloting이다.** `exp.settings.params["runMode"]`는 코드로
`Experiment()`를 새로 만들면 기본값이 `0`인데, `allowedLabels`를 실제로 찍어보면
`['Piloting', 'Running']` 순서라 `0 = Piloting`, `1 = Running`이다. 손대지 않고 저장하면
Builder에서 열었을 때 항상 Piloting 모드로 뜬다 - Piloting은 실제 실행과 달라서(사람이 겪은
증상: 안내 문구는 괜찮았지만 스트룹 자극 텍스트가 이상하게 나옴) 최종 실행 확인으로 쓰면 안 된다.
**`exp.settings.params["runMode"].val = 1`로 명시적으로 Running을 지정한다.**

**다섯 번째 함정: 파이썬 문자열의 줄바꿈(`\n`)을 코드 생성용 문자열에 한 겹 더 이스케이프해서
쓰면 안 된다.** 이 psyexp 생성 스크립트 자체를 bash heredoc으로 만들다가, 텍스트 안에
`\\n`(백슬래시 두 개)을 썼더니 그게 그대로 파이썬 문자열 리터럴에 들어가서 실행 시
`\n`이라는 리터럴 두 글자(줄바꿈이 아니라 "백슬래시-n" 그 자체)가 화면에 찍혔다 - 안내 문구가
줄바꿈 없이 "...\n\n..." 그대로 보였다 (사람이 Run에서 실제로 봄). 실제 줄바꿈이
필요하면 파이썬 문자열에는 `\n`(백슬래시 한 개)만 써야 한다 - 생성 스크립트를 쓰는 도구(bash
heredoc 등)가 백슬래시를 이스케이프하지 않는지 항상 확인한다.

## 12. `Full-screen window=True` + `-x`(터미널에서 바로 실행) 조합 = Mac 전체 먹통 (실제로 강제종료까지 간 사고)

`Full-screen window: True`로 설정된 `.psyexp`를 컴파일한 `_lastrun.py`를
`/Applications/PsychoPy.app/Contents/MacOS/PsychoPy -x`로 (Claude가 사용자 확인 없이) 그냥
돌렸다가, 전체화면 창이 뜬 채로 **어떤 키 입력도(Escape 포함) 전혀 먹히지 않는** 상태가 됐다.
Dock으로도, Cmd+Tab으로도 빠져나올 방법이 없었고 결국 **Mac을 강제종료 후 재부팅**해야 했다.

**원인은 명확히 확인되지 않았다** - 짐작으로는 터미널(Bash 서브프로세스)에서 띄운 전체화면
pyglet/PsychToolbox 창이 macOS 입력 포커스를 제대로 못 받는 상태로 디스플레이만 통째로
캡처해버린 것으로 보이지만, 추측성 수정 대신 **재발 자체를 막는 쪽으로 대응한다.**

**절대 규칙:**
- **`Full-screen window=True`인 `.psyexp`/스크립트는 Claude가 `-x`로도, 어떤 방식으로도
  먼저 돌려보지 않는다.** 구조 검증(문법 오류, flow 순서, CSV 생성 확인)이 필요하면 `Full-screen
  window`를 일시적으로 `False`로 바꾼 임시 사본으로만 돌린다.
- **GUI를 띄우는 실행(윈도우 모드 포함)은 매번 사용자에게 먼저 묻고 동의를 받는다** - 한 번
  허락받았다고 다음에도 자동으로 돌리지 않는다.
- 전체화면 최종 실행 확인은 **사람이 Builder/Coder에서 직접 Run 버튼을 눌러서** 한다 (9번 항목) - 이게 유일하게 안전하고 신뢰할 수 있는 방법이다.
- 만에 하나 Claude가 띄운 GUI 프로세스가 응답을 안 하면, 강제종료 전에 먼저 `pkill -f
  "PsychoPy.app/Contents/MacOS/python"`으로 프로세스를 터미널에서 죽일 수 있는지 시도한다.
