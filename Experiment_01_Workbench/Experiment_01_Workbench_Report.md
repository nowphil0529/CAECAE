# Experiment 01 (Workbench) — 단일 알루미늄 방열핀 정상상태 열해석, Workbench 재현

- **해석 프로그램**: ANSYS Workbench 2026 R1 Student (Mechanical + MAPDL 솔버, Build 26.1)
- **실행일**: 2026-11-03
- **목적**: MAPDL 배치로 검증한 Experiment 01과 **같은 모델을 Workbench에서 다시 풀어**, Workbench 자동화 경로(SpaceClaim → Engineering Data → Mechanical → 솔버)가 올바르게 작동하는지 확인한다. 이후 하우징 해석은 이 경로를 사용한다.
- **성격**: 해석 도구 검증(verification). 실험값과의 비교(validation)는 아니다.

## 1. 모델 (Experiment 01과 동일)
| 항목 | 값 |
|---|---|
| 형상 | 직육면체 핀, 길이 20 mm(x) × 두께 2 mm(y) × 폭 100 mm(z), SpaceClaim 스크립트로 생성 → STEP |
| 재료 | Al6061, k = 167 W/(m·K) (Engineering Data에 직접 정의) |
| 경계조건 | 뿌리면(x=0) 60 °C 고정 / 나머지 5개 면 대류 h = 15 W/(m²·K), 25 °C |
| 메시 | 8-절점 선형 육면체(SOLID278), 모서리 분할 두께 8 · 길이 40 · 폭 80 (MAPDL fine 메시와 동일) |
| 면 지정 방식 | 면 번호가 아니라 면 중심 좌표로 선택 (x 최소 면 = 뿌리) |

## 2. 결과 비교 (같은 메시)

| 항목 | 1차원 이론 | MAPDL 배치 | Workbench | WB − MAPDL |
|---|---|---|---|---|
| 노드 / 요소 | — | 29,889 / 25,600 | 29,889 / 25,600 | 0 |
| 최고온도 | 60 °C | 60.000000 °C | 60.000000 °C | 0 |
| 최저온도 | — | 59.273153 °C | 59.273151 °C | −1.5×10⁻⁶ K |
| 핀 끝 중심 온도 (= 끝면 최대) | 59.307443 °C | 59.318264 °C | 59.318264 °C | −4×10⁻⁷ K |
| 핀 끝면 절점 평균 | 59.307443 °C | 59.306950 °C | 59.306949 °C | −6×10⁻⁸ K |
| 뿌리→끝 온도 강하 (중심) | 0.692557 K | 0.681736 K | 0.681736 K | 4×10⁻⁷ K |
| 뿌리 유입 열량 (반력) | 2.217277 W | 2.217192 W | 2.217192 W | 9×10⁻¹¹ W |
| 대류 방열량 | 2.217277 W | 2.217192 W | 2.217192 W | −9×10⁻¹⁰ W |

- Workbench와 MAPDL의 차이는 최대 1.5×10⁻⁶ K로, Workbench가 결과를 단정밀도로 저장하는 데서 오는 수준이다. **두 경로는 같은 해를 준다.**
- 이론값과의 차이(핀 끝 중심 +0.0108 K, 강하량의 −1.56 %)는 MAPDL 보고서에서 설명한 3차원 효과(좁은 옆면의 냉각으로 폭 방향 온도 기울기 발생)이며, Workbench에서도 똑같이 재현되었다.
- 뿌리 유입 열량과 대류 방열량이 일치하여 에너지 보존이 성립한다.
- 끝면 "평균"은 Mechanical이 출력하는 절점 산술평균이므로 MAPDL의 절점 산술평균과 비교했다. 면적가중 평균(59.30747 °C)은 MAPDL 보고서 참고.
- 솔버 로그(`logs/wb_solve.out`): 오류 0건, 경고 2건(요소 형상 검사 비활성 — Workbench 기본값 / 대류용 표면요소 SURF152에 재료 속성 없음 — 정상). 결과에 영향 없음.

![Workbench 온도 분포](images/wb_temperature.png)

## 3. 실행 중 발생한 문제와 해결

### 핵심 원인: ANSYS 사용자 언어 설정이 한국어(`lang=ko`)
- 증상: Workbench가 Mechanical을 여는 순간 Mechanical(`AnsysWBU.exe`)이 매번 강제 종료 (`ntdll.dll`, 0xc0000374 / 0xc0000005). Workbench에는 "Unable to set display parameters property in Mechanical"로 표시됨.
- 원인: `%APPDATA%\Ansys\v261\languagesettings.txt`가 Windows 지역 설정을 따라 `lang=ko`로 생성됨. Mechanical은 한국어 UI가 없어(지원: de, en-us, fr, ja, zh) 독일어(`de`) 설정 폴더로 대체 생성되었고, 설정값 조회 중 "Index out of bounds" 스크립트 오류 후 비정상 종료.
- 해결: `languagesettings.txt`를 `lang=en-us`로 변경, 잘못 생성된 `de` 설정 폴더 2개는 `de_backup_20261103`으로 이름 변경(삭제하지 않음). 원본은 `languagesettings.txt.bak_ko`로 보관.
- 되돌리기: 백업 파일/폴더 이름을 원래대로 바꾸면 된다(되돌리면 Mechanical이 다시 실행되지 않음).

### 원인이 아니었던 것 (시험으로 배제)
| 의심 | 시험 | 결과 |
|---|---|---|
| 학생 라이선스 중복 (MAPDL GUI 실행 중) | MAPDL 종료 후 재실행 | 같은 충돌 (단, 라이선스 1개 제한은 사실 — Mechanical과 MAPDL 동시 실행 불가) |
| 한글 경로 | 영문 경로 폴더에서 실행 | 같은 충돌 |
| 그래픽 표시 | 배치 모드(`-B`) | 같은 충돌 |
| Python 경로 충돌 | 실행 환경에서 Python 경로 제거 | 같은 충돌 |
| 관리자 권한 | 일반 권한으로 실행 | 같은 충돌 |
| 그래픽 드라이버 | NVIDIA 고성능 지정 (시험 후 원복) | 같은 충돌. 덤프상 그래픽 드라이버는 로드 전이었음 |
| SpaceClaim 형식 | STEP 형식 사용 | 같은 충돌 (STEP은 이후 기본 형식으로 유지) |

### 기타
- 이미지 내보내기 오류: 사용자 지정 해상도에는 `CurrentGraphicsDisplay = False`가 필요하여 추가.
- 강제 종료한 세션이 남긴 프로젝트 잠금 파일(`.lock`)은 삭제 후 재실행.
- `ansys-mapdl-reader` 0.56은 2026 R1 결과 파일(.rth)을 읽지 못함 → Mechanical이 직접 출력한 값으로 비교.

## 4. 결론
- Claude Code가 Workbench를 스크립트로 제어하여 형상 생성부터 결과 추출까지 자동 실행했다.
- Workbench 결과는 같은 메시의 MAPDL 결과와 10⁻⁶ K 이내로 일치하고, 1차원 이론과의 관계도 MAPDL과 동일하다.
- 따라서 이후 하우징 해석은 Workbench 경로로 진행할 수 있다.

## 부록 A. 실행 방법
```powershell
$e = "$env:FIN_CAE_ROOT\Experiment_01_Workbench"   # FIN_CAE_ROOT = 저장소 폴더 (docs/02 참고)
# 1) 형상 (SpaceClaim, 화면 없이)
& 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\scdm\SpaceClaim.exe' /RunScript="$e\scripts\sc_fin_geometry.py" /Headless=True /Splash=False /Welcome=False /ExitAfterScript=True
# 2) Workbench + Mechanical (화면 표시, 해석 후 창 유지)
& 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe' -I -R "$e\scripts\wb_exp01.wbjn"
# 3) 비교표
& "$env:USERPROFILE\ansys-work\.venv\Scripts\python.exe" "$e\scripts\postprocess_wb.py"
```
주의: 학생 라이선스는 해석 세션 1개만 허용하므로 MAPDL과 Workbench Mechanical을 동시에 열지 않는다.

## 부록 B. 파일
| 파일 | 내용 |
|---|---|
| `scripts/sc_fin_geometry.py` | SpaceClaim 형상 스크립트 (.scdocx + .stp 저장) |
| `scripts/wb_exp01.wbjn` | Workbench 저널 (시스템 생성, 재료, 형상, Mechanical 실행) |
| `scripts/mech_exp01.py` | Mechanical 스크립트 (메시, 경계조건, 해석, 결과, 이미지) |
| `scripts/postprocess_wb.py` | 이론·MAPDL·Workbench 비교표 생성 |
| `geometry/fin_20x2x100.stp`, `.scdocx` | 형상 파일 |
| `wb_project/exp01_wb.wbpj` | Workbench 프로젝트 (Workbench에서 바로 열 수 있음) |
| `results/mechanical_results.json` | Mechanical 출력값 |
| `results/exp01wb_theory_mapdl_workbench.csv` | 3자 비교표 |
| `logs/wb_journal_log.txt`, `results/mech_log.txt`, `logs/wb_solve.out` | 저널·Mechanical·솔버 로그 |
| `images/wb_mesh.png`, `images/wb_temperature.png` | Workbench 메시·온도 이미지 |
