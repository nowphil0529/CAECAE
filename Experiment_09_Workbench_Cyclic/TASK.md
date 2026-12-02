# 실험 09 작업 지시서: Workbench 순환 대칭 조각 모델

> 이 파일은 **다른 노트북의 Claude Code 세션**이 읽고 바로 작업하도록 쓴 지시서다.
> 사용자에게는 항상 한국어로, 쉬운 말로, 결과가 나올 때마다 중간 보고한다.

## 0. 왜 하나

리포트(최대 12쪽)에서 교수님이 가장 중요하게 보는 것은 **대칭으로 모델을 줄인 방법**과 **메시를 짠 논리(요소 모양·차수, 개수, 수렴)**다.
구조·모달의 대칭 모델(1/24 순환 대칭)은 지금 MAPDL 명령어로만 있어서 **ANSYS 화면 그림이 없다.** Workbench 모델(실험 06, 07)은 대칭 없는 360°다.
이번 실험은 **같은 순환 대칭 조각 모델을 Workbench Mechanical로 만들어**, 대칭 설정·메시·수렴·결과를 Workbench 화면과 숫자로 확보한다.

## 1. 먼저 읽을 것

| 파일 | 왜 |
|---|---|
| `README.md` | 프로젝트 전체, 추천 설계 H30·t2·N24 |
| `docs/04_symmetry_mesh.md` | 대칭·메시 규칙 (이번 모델이 따라야 할 규칙) |
| `docs/03_troubleshooting.md` | 이미 겪은 Workbench/SpaceClaim/Mechanical 문제와 해결법 |
| `Experiment_06_Workbench_Modal/scripts/` | **출발점.** `sc_housing_geometry.py`(SpaceClaim) → `wb_exp06.wbjn`(저널) → `mech_exp06.py`(Mechanical) 구조를 그대로 복사해서 고친다 |
| `Experiment_05_Modal/Experiment_05_Report.md`, `apdl/housing_modal.inp` | MAPDL 순환 대칭 모델 (비교 기준값과 메시 규칙) |
| `Experiment_07_Thermal_Stress/scripts/wb_exp07.wbjn`, `mech_exp07.py` | (선택 작업 P5) Static → 예응력 Modal 연결 방법 |

## 2. 준비 확인 (작업 전에 사용자와 함께)

1. ANSYS Student 2026 R1 설치 (`C:\Program Files\ANSYS Inc\ANSYS Student\v261`)
2. `%APPDATA%\Ansys\v261\languagesettings.txt` 내용이 `lang=en-us`인지. `lang=ko`면 Mechanical이 켜지자마자 죽는다. 바꾸기 전에 사용자에게 묻고 원본을 백업한다.
3. 저장소 위치: `%USERPROFILE%\Desktop\fin-housing-cae` (영어 경로). 다른 곳이면 `$env:FIN_CAE_ROOT`를 그 경로로.
4. 학생판은 솔버를 **한 번에 하나만** 돌린다. 다른 ANSYS 창이 열려 있으면 닫는다.
5. 작업 브랜치: `git checkout -b exp09`

## 3. 모델 사양

| 항목 | 값 |
|---|---|
| 설계 | H30·t2·N24 (핀 높이 30 mm, 두께 2 mm, 24개) |
| 하우징 | 안쪽 반지름 36 mm, 바깥 반지름 40 mm, 길이 100 mm (z 방향) |
| 핀 | 실험 06과 같게: 벽 두께 중간(r = 38 mm)부터 r = 70 mm까지의 직사각형, 벽과 합침 |
| 조각 | **15° 부채꼴**, 핀 1개가 조각 가운데(θ = 0°)에 오도록 θ = −7.5° ~ +7.5° |
| 재료 | Al6061-T6: E 68.9 GPa, ν 0.33, ρ 2700 kg/m³ (P5 하면 α 23.6×10⁻⁶ /K) |
| 경계조건 | **벽 끝면(z = 0, 100 mm)만 고정, 핀 끝면은 자유.** 실험 06처럼 끝면에 핀 뿌리 호(r = 40 mm)를 새겨(imprint) 면을 나눈다 |
| 대칭 | Mechanical **Symmetry → Cyclic Region**. Low/High 경계 = 조각의 두 옆면(θ = ±7.5°), z축이 축인 원통 좌표계 |
| 모달 | 조화 지수 0 ~ 12 전부, 조화 지수마다 6개 모드 (실험 05와 같은 조건) |
| 메시 (기본) | **2차 육면체**(sweep 또는 MultiZone), 핀 두께 방향 **2칸**, 단면 요소 약 **1.25 mm**, 길이 방향 **40칸** (실험 05 MAPDL 규칙과 같게) |

순환 대칭 Low/High 면의 메시는 서로 일치해야 한다. Mechanical이 Cyclic Region에서 맞춰 주는지 확인하고, 안 되면 Match Control을 쓴다.
Mechanical 스크립트에서 순환 대칭·조화 지수 설정 API 이름이 확실하지 않으면 ANSYS 도움말이나 Mechanical의 기록 기능으로 확인하고, 실제로 쓴 API를 로그에 남긴다.

## 4. 비교 기준값 (이미 있는 결과)

| 설계 | MAPDL 순환 대칭 (실험 05, 예응력 없음) | Workbench 360° (실험 06) |
|---|---|---|
| H30·t2·N24 가장 낮은 핀 모드 | 1773.7 Hz (조화 지수 5) | 1777.3 Hz |
| H30·t1·N24 | 936.4 Hz | — |
| H30·t3·N24 | 2474.4 Hz | — |
| 질량 (360° 환산) | 646.7 g | 646.7 g |

합격 판단: Workbench 조각 결과가 MAPDL과 **약 0.5 % 이내**면 정상. 그보다 크게 다르면 경계조건(핀 끝면이 고정됐는지), 대칭 면 지정, 메시부터 의심하고 사용자에게 보고한다. **결과를 기준값에 맞추려고 조건을 바꾸지 않는다.**

## 5. 할 일 (우선순위 순)

### P1. 조각 형상 (SpaceClaim)
- `scripts/sc_sector_geometry.py`: 실험 06 스크립트를 고쳐 15° 조각을 만든다. 파라미터 H, t를 맨 위 변수로 (P4에서 t1, t3도 만들 수 있게).
- 저장: `geometry/sector_H30_t2_N24.scdoc`, `.stp`
- 확인: 부피 × 24 × 2700 kg/m³ ≈ 646.7 g

### P2. 순환 대칭 모달 (Workbench + Mechanical)
- `scripts/wb_exp09.wbjn`, `scripts/mech_exp09.py`: 실험 06 저널·스크립트를 고친다.
- Mechanical에서: 재료 → 원통 좌표계 → Cyclic Region → 메시(위 기본 규칙) → 벽 끝면 고정 → 모달(조화 지수 0~12, 6모드) → 결과 내보내기.
- 결과: 조화 지수별 진동수 전체를 `results/sector_modes_H30_t2_N24.csv` (열: harmonic_index, mode, freq_Hz)와 `results/mechanical_results.json`(절점·요소 수, 가장 낮은 핀 모드, 질량)에 저장.

### P3. 메시 수렴 (Workbench)
- 같은 모델에서 단면 요소 크기만 3단계로: **2.5 / 1.25 / 0.625 mm** (길이 방향 20 / 40 / 80칸, 핀 두께 방향은 2 / 2 / 4칸). 학생판 한도(약 12.8만 절점)를 넘으면 가장 촘촘한 단계를 한도 안으로 조정하고 기록한다.
- 결과: `results/mesh_convergence.csv` (열: level, element_size_mm, axial_div, thickness_div, nodes, elements, f_lowest_Hz, change_pct)
- 리포트 표에 바로 쓸 값이다.

### P4. 두께 후보 (Workbench)
- 같은 기본 메시 규칙으로 **H30·t1·N24**, **H30·t3·N24** 조각을 만들어 모달.
- 결과: `results/sector_modes_H30_t1_N24.csv`, `..._t3_...csv`, 가장 낮은 핀 모드를 JSON에 추가.
- 설계 선정 근거(t1은 1040 Hz 미만으로 탈락, t3는 무거움)를 Workbench 숫자로 확보하는 게 목적.

### P5. (선택, 시간 남으면) 예응력 모달
- 실험 07 방식: Static Structural(균일 74.86 °C, 기준 25 °C, α 23.6×10⁻⁶ /K, 벽 끝면 고정) → Modal(예응력) 연결, 조각 모델 + 순환 대칭.
- 기준값: MAPDL 예응력 1775.0 Hz (+0.07 %), Workbench 360° 예응력 1778.6 Hz.

### P6. 리포트용 그림 (모두 `images/`, PNG 1600 × 1000)
실험 06 `export()` 설정을 그대로 쓴다 (`CurrentGraphicsDisplay = False`, EnhancedResolution, ImageAndLegend).

| 파일 | 내용 | 리포트 |
|---|---|---|
| `wb_sector_geometry.png` | 조각 형상 iso | 4.3 대칭 |
| `wb_cyclic_region.png` | Cyclic Region 선택 화면 (Low/High 면 강조) | 4.3 대칭 |
| `wb_sector_fixed_support.png` | 벽 끝면만 고정된 화면 | 4.3 경계조건 |
| `wb_sector_mesh.png` | 조각 메시 iso | 4.4 메시 |
| `wb_sector_mesh_front.png` | z축 방향(정면)에서 본 단면 메시, 핀 두께 2칸이 보이게 확대 | 4.4 메시 |
| `wb_sector_mode_lowest.png` | 가장 낮은 핀 모드, 가능하면 **360°로 확장해서** 표시 | 5.2 모달 |
| `wb_cad_360.png` | 실험 06 360° 형상(`Experiment_06_Workbench_Modal/geometry/housing_H30_t2_N24.stp`) iso 그림 | 4.1 CAD |
| `wb_tree_screen.png` | Mechanical 트리가 보이는 전체 화면 (Cyclic Region, 메시, 모달이 보이게) | 부록 또는 4.4 |

## 6. 끝나면

1. `Experiment_09_Report.md`를 짧게 쓴다: 목적, 모델, 메시, 결과 표(조각 vs MAPDL vs 360°, 메시 수렴, t1·t2·t3), 문제와 해결, 파일 목록. 숫자는 실제로 나온 값만.
2. `docs/03_troubleshooting.md`에 새로 겪은 문제가 있으면 추가.
3. 커밋·푸시: `git add Experiment_09_Workbench_Cyclic docs` → `git commit` → `git push -u origin exp09`
   - **올리지 않을 것**: `wb_project/`, 솔버 파일(.rst, .db, .mechdb 등). `.gitignore`가 이미 막는다. 그림·CSV·JSON·스크립트·보고서만.
4. 사용자에게 결과 요약(조각 vs MAPDL 차이 %, 수렴 표, t1·t3 값)과 푸시 완료를 알린다. 원래 노트북에서 이 브랜치를 받아 리포트에 반영한다.

## 7. 원칙

- 실행하지 않은 결과를 성공한 것처럼 말하지 않는다. 실패하면 실패했다고, 로그와 함께 보고한다.
- 조건·기준을 결과에 맞춰 바꾸지 않는다.
- 그래프는 데이터만 (기준선, 음영, 꾸민 제목 없이).
- 시스템 설정 변경, 설치, 중요한 파일 삭제·덮어쓰기는 사용자에게 먼저 묻는다.
