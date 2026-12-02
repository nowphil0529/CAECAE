# 실제로 겪은 문제와 해결법

ANSYS Student 2026 R1 + Windows 11(한국어) 환경에서 이 프로젝트를 하면서 실제로 겪은 문제입니다.

---

## 1. Mechanical이 켜지자마자 꺼짐

**증상**
- Workbench에서 Mechanical(`AnsysWBU.exe`)을 열 때마다 강제 종료 (`ntdll.dll`, 0xc0000374 / 0xc0000005)
- Workbench에는 "Unable to set display parameters property in Mechanical"로 표시

**원인**: `%APPDATA%\Ansys\v261\languagesettings.txt`가 Windows 지역 설정을 따라 `lang=ko`로 만들어집니다. Mechanical에는 한국어 UI가 없어서(지원: de, en-us, fr, ja, zh) 설정을 읽다가 "Index out of bounds" 오류 후 종료됩니다.

**해결**
1. `languagesettings.txt`를 백업한 뒤 내용을 `lang=en-us`로 바꿉니다.
2. 같은 폴더에 잘못 생긴 `de` 설정 폴더가 있으면 이름을 바꿔 둡니다(지우지 않아도 됨).

**원인이 아니었던 것** (하나씩 시험해서 배제): 라이선스 중복, 한글 경로, 그래픽 드라이버, 배치 모드, Python 경로 충돌, 관리자 권한, CAD 형식.

---

## 2. MAPDL이 한글 경로를 못 읽음

**증상**: 한글 폴더로 옮긴 뒤 `/INPUT ... does not exist`

**원인**: MAPDL은 입력 파일 **안의** `/INPUT` 경로에 들어간 한글을 깨뜨립니다. 명령줄 인자(`-dir`, `-i`, `-o`)의 한글 경로는 정상입니다.

**해결**
- 저장소를 **영어 경로**에 둡니다.
- `/INPUT`에는 상대경로를 씁니다(`..\..\apdl\`).
- Fluent와 MAPDL 계산은 `%USERPROFILE%\ansys-work\` 같은 영어 경로 작업 폴더에서 하고, 결과만 복사해 옵니다. 이 저장소의 스크립트는 그렇게 짜여 있습니다.

---

## 3. 솔버가 실행되지 않음 (학생 라이선스)

학생판은 해석 세션을 **한 번에 하나만** 허용합니다. Fluent가 켜져 있으면 MAPDL과 Mechanical이 실행되지 않습니다. MAPDL GUI가 열려 있어도 마찬가지입니다.
→ `python fl_session.py stop`으로 Fluent를 닫고, 남은 `ANSYS261.exe`, `fl*.exe` 프로세스가 없는지 확인합니다.

한도: 구조해석 약 12.8만 절점, Fluent 약 100만 셀. 넘으면 대칭 모델을 써야 합니다([04_symmetry_mesh.md](04_symmetry_mesh.md)).

---

## 4. Fluent (PyFluent)

| 문제 | 해결 |
|---|---|
| 스크립트가 끝나면 Fluent 연결이 끊김 | `connect()`로 받은 solver 객체를 변수에 계속 들고 있어야 합니다. 버리면 gRPC 연결이 닫힙니다 |
| `iterate`가 오류를 내도 예외가 안 남 (예: "uninitialized flow field") | 반복 전후 값이 똑같으면 실패로 처리합니다. `run_case.py`, `run_housing.py`에 넣어 두었습니다 |
| 복사 모델을 켤 때마다 "Available material properties or methods have changed" 창 | 무해합니다. 계산을 막지 않습니다 |
| `server_info.txt` | Fluent 접속 비밀번호가 들어 있습니다. 출력하거나 올리지 마세요(`.gitignore`에 포함) |
| 2D 모델 결과가 실험보다 75% 작음 | 짧은 원통은 축방향 흐름이 중요합니다. 3D 모델이 필요합니다(실험 02 §3) |

---

## 5. Workbench / Mechanical 스크립트

| 문제 | 해결 |
|---|---|
| 이미지 내보내기 오류 | 사용자 지정 해상도로 저장하려면 `CurrentGraphicsDisplay = False`가 필요합니다 |
| 계산 뒤 "An unknown error occurred during solution", 상태가 "Solve Required" | 솔버 출력이 RUN COMPLETED이고 결과 파일이 있으면 정상입니다. 결과는 Mechanical에서 정상으로 읽힙니다 |
| 강제 종료 뒤 프로젝트가 안 열림 | 프로젝트 폴더의 `.lock` 파일을 지웁니다 |
| `ansys-mapdl-reader` 0.56이 2026 R1 `.rth`/`.rst`를 못 읽음 | Mechanical 스크립트 안에서 결과 값을 JSON으로 내보냅니다(`results/mechanical_results.json`) |
| 질량이 CAD 값과 3% 다름 | 해석에 쓰는 값은 메시 기준입니다. `solve.out`의 TOTAL MASS로 확인합니다 |
| Mechanical 형상 길이 단위 | mm입니다. 좌표로 면을 고를 때 주의합니다 |
| 예응력 모달에서 구속 충돌 | 모달 쪽 고정 조건을 지웁니다. 예응력 모달은 정적 해석의 구속을 그대로 씁니다 |
| 열팽창계수 입력 | `SetData(SheetName="Coefficient of Thermal Expansion", SheetQualifiers={"Definition": "Secant", "Behavior": "Isotropic"}, ...)` |
| 면 번호가 실행마다 바뀜 | 면 번호 대신 **면 중심 좌표**로 고릅니다 |

---

## 6. SpaceClaim 스크립트

| 문제 | 해결 |
|---|---|
| 저수준 API에 Python 리스트를 넘기면 오류 | `List[Body](...)`, `List[ITrimmedCurve](...)`로 바꿔 넘깁니다 |
| 스크립트가 아무 반응 없이 실행되지 않음 | 화면 없이 남아 있는 `SpaceClaim.exe` 프로세스를 종료합니다 |
| 벽 끝면만 고정하고 핀 끝면은 자유로 두고 싶음 | 끝면에 핀 뿌리 경계(r = 40 mm 호)를 새겨(imprint) 면을 나눕니다(`sc_housing_geometry.py`) |

---

## 7. MAPDL 명령

| 문제 | 해결 |
|---|---|
| `Invalid character in parameter name ... AX(1)` | `AX`, `AY`, `AZ`는 MAPDL 예약어입니다. 배열 이름을 바꿉니다 |
| "Both solid model and finite element model boundary conditions" 경고 | 온도는 `D`(절점), 대류는 `SFA`(면)로 섞어 넣었기 때문입니다. 둘 다 면(`DA`, `SFA`)으로 넣습니다 |
| 면 중심에 절점이 없음 | 분할 수를 짝수로 합니다 |
| 선을 따라 결과를 뽑으면 값이 이상함 | 절점 루프(`*GET,NODE,S`)는 중간 절점 때문에 틀립니다. `PATH`/`PDEF`/`PAGET`을 씁니다 |
| `NSORT` 부호 있는 값 정렬이 이상함 | 5번째 인자는 절댓값 정렬(KABS)입니다. 0으로 둡니다 |

---

## 8. 해석 결과 해석에서 주의할 점

| 상황 | 판단 |
|---|---|
| 메시를 줄일수록 최대 응력이 계속 커짐 | **응력 특이점**(날카로운 모서리 + 고정/자유 경계)입니다. 메시에 수렴하는 위치의 값을 대표 응력으로 씁니다(실험 07) |
| 진동수가 이론보다 높음 | 경계조건을 확인합니다. 이 프로젝트에서는 핀 끝면까지 고정한 실수였습니다(실험 05) |
| CFD 열량이 실험보다 일관되게 작음 | 방향이 일정하면 빠진 물리가 있다는 뜻입니다. 이 경우는 복사였습니다(실험 02) |
| 손계산과 CFD 온도가 크게 다름 | 가정한 h가 맞는지 의심합니다. h = 15 가정이 실제(5.4)보다 약 3배 컸습니다(실험 03) |
