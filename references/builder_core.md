# Builder(.psyexp) 작업 핵심 함정

새 실험 작업 전에는 이 파일만 읽는다. 사고 경위와 Coder(.py) 전용 함정은 `psychopy_environment.md`에 있다.

## 실행
- 생성 스크립트는 `/Applications/PsychoPy.app/Contents/MacOS/PsychoPy -x <절대경로>`로 돌린다. 번들 python을 직접 실행하면 `init_fs_encoding` 에러로 죽는다.
- 검증은 `psychopy.scripts.psyexpCompile.compileScript(infile, outfile)`로 컴파일하고 `python -m py_compile`로 문법만 확인한다. 컴파일된 파일은 BOM이 붙어 있어서 `ast.parse`에 바로 넣으면 실패한다.
- GUI 실행(Run)은 매번 사용자 동의를 받는다. `Full-screen window=True`인 실험은 Claude가 절대 실행하지 않는다(Mac이 먹통 된 사고가 있었음).

## 생성(psychopy.experiment API)
- `flow.addRoutine(r, pos)`와 `addLoop(loop, start, end)`는 리스트 `insert`다. 인덱스를 정수로 계산하고, 저장 후 `loadFromXML`로 flow를 출력해서 확인한다. `integrityCheck()`는 순서 오류를 잡아주지 않는다.
- conditions 열을 쓰는 파라미터는 `params[x].updates = "set every repeat"`로 설정한다. 기본값 constant면 첫 시행 값이 고정된다.
- 숫자 파라미터(ori, pos, size)는 `$` 없이 `ori="orientation"`으로 쓴다. `$orientation`으로 쓰면 컴파일 문법 오류가 난다. 문자열과 색 파라미터는 `$` 붙임.
- `Experiment info`에 `participant` 키가 있어야 한다. 없으면 Run할 때 KeyError가 난다.
- `runMode` 기본값 0은 Piloting이다. `runMode = 1`(Running)로 지정한다.
- 생성 스크립트를 heredoc으로 만들 때 `\\n`을 쓰면 화면에 글자 그대로 찍힌다. 줄바꿈은 `\n` 하나만 쓴다.
- 폴리곤 `nVertices`를 시행마다 바꾸면(set every repeat) 도형이 무너진다. 꼭짓점 수는 고정값으로 둔다.
- 조건 리스트를 셔플하는 code 컴포넌트는 그 값을 쓰는 컴포넌트보다 위에 둔다.

## psyexp XML 직접 수정(ElementTree)
- code 컴포넌트 값의 줄바꿈은 문자열 `&#10;`로 저장한다(파일 안에서는 `&amp;#10;`). 읽을 때는 `&#10;`을 `\n`으로 바꿔서 읽는다.
- Builder에서 루틴을 끝내려면 Each Frame에 `continueRoutine = False`를 쓴다. End Routine은 루틴이 끝난 뒤에 실행된다.
- 사용자가 Builder에 파일을 열어 두었으면 수정 후 "저장하지 말고 닫았다 다시 열기"를 안내한다.

## 자극과 데이터
- 한글 TextComponent: `wrapWidth`를 비워 두면 units별 기본값(height/norm 단위면 1)이 들어가서 글자가 찌그러진다. 넉넉한 값(예: 5)을 명시하고 font도 지정한다. 렌더링 상태는 사람이 화면으로 확인한다.
- conditions에 숫자처럼 보이는 열이 있으면 pandas가 int로 읽는다. 키 입력과 비교하기 전에 `str()`로 감싼다.
- matplotlib에서 한글을 쓰려면 그리기 전에 `rcParams["font.family"]="AppleGothic"`, `axes.unicode_minus=False`를 설정한다.
- 시행별로 남겨야 할 값은 `expInfo`에 넣지 말고 `thisExp.addData()`로 저장한다(`expInfo` 값이 시행마다 기록되는지는 확인되지 않았다).
