# 실험 10 분담 A 메모: P1·P2 (필렛 없음, 양끝 Fixed)

기준 문서: `TASK.md`, `WORK_A_friend_P1_P2.md`. 결과 표: `results/A_corner_refinement.csv`.
노트북 A, 2026-12-03 06:44~07:09. ANSYS Student 2026 R1, Workbench Mechanical, 15° 순환 대칭 조각.

## 1. 결론

- **P1:** WORK_A 3절 확인표가 실험 09 P8-1과 모두 0.01 % 이내로 같았다. 핀 뿌리 선(Path B)의 응력은 z = 90 mm까지 64~87 MPa로 평평하고, **끝면에서 약 5 mm 안쪽(z > 95)에서만 급증**한다. 벽 중간 선(Path C)은 끝면까지 72~90 MPa로 평평하다.
- **P2:** 모서리만 국부 세분화(0.625 → 0.3125 → 0.156 mm)하면 끝면 최대 응력이 **349 → 369 → 715 MPa**(평균), **649 → 1037 → 1740 MPa**(비평균)로 계속 커진다. 변화량도 줄지 않는다(+6 %, +94 %). TASK.md 4절 기준으로 **특이점**이다.
- 세분화하면 최대점이 핀 뿌리 옆 벽 모서리(y ≈ −2 mm)에서 **끝면의 r = 40 mm 선 가운데(x 40, y 0, z 100)**로 옮겨 간다. 이 선은 "고정된 벽 끝면"과 "자유로운 핀 끝면"의 경계다. TASK.md 0절의 원인 후보 2(구속)가 드러난 것으로 본다.
- **끝면에서 떨어진 곳은 수렴한다.** 벽 중앙 `wall_mid_max`는 95.48~95.74 MPa(변화 0.3 % 이내)다. 필렛 없는 핀 뿌리 선의 길이 중앙부 `fillet_mid_max`(z = 30~70)도 85.7 → 87.5 → 86.5 → 87.0 → 87.4 MPa로, P2 마지막 두 단계 차이가 0.4 %다. 날카로운 핀 뿌리라도 길이 중앙부에서는 응력이 발산하지 않았다.

## 2. 조건 (TASK.md 2.1과 같음, 바꾸지 않음)

H30·t2·N24, 실험 09 형상 `sector_H30_t2_N24.stp` 그대로(필렛 없음), Al6061-T6(E 68.9 GPa, ν 0.33, α 23.6×10⁻⁶ /K Secant), 균일 74.86 °C, 기준 25 °C, 벽 끝면(z = 0, 100, r ≤ 40 mm) Fixed Support, 핀 끝면 자유, Cyclic Region. 끝면 분류는 실험 09와 같다(벽 끝면 39.94 mm² 2개, 핀 끝면 60.03 mm² 2개).

## 3. 메시

| case | 방법 | 전체 크기 | 국부 크기 (구 반지름) | 길이 방향 | 절점 | 요소 |
|---|---|---|---|---|---|---|
| P1_1.25 | MultiZone, 2차 | 1.25 mm | — | 40칸 균일 | 16,005 | Hex20 2,800 |
| P1_0.625 | MultiZone, 2차 | 0.625 mm | — | 40칸 균일 (핀 두께 4, 벽 4) | 53,201 | Hex20 10,880 |
| P2_0.625 | MultiZone, 2차 | 1.25 mm | 0.625 mm (3 mm) | 40칸, 양끝 Bias 10.03 | 20,485 | Hex20 3,600 |
| P2_0.3125 | MultiZone, 2차 | 1.25 mm | 0.3125 mm (3 mm) | 40칸, 양끝 Bias 26.08 | 28,997 | Hex20 5,120 |
| P2_0.156 | MultiZone, 2차 | 1.25 mm | 0.156 mm (3 mm) | 40칸, 양끝 Bias 63.63 | 43,333 | Hex20 7,680 |

- 모든 경우 2차 육면체(SOLID186 Hex20) 100 %이고, 절점 한도(64,000) 안이다. 구 반지름은 줄이지 않았다.
- 구 중심: 좌표계 원점 (39.987, +1, 100) mm (WORK_A 4절).

## 4. 결과

### 4.1 P1 확인표 (`results/A_check_exp09.csv`)

| 값 | 1.25 mm | 0.625 mm | 실험 09와 차이 |
|---|---|---|---|
| 절점 | 16,005 | 53,201 | 같음 |
| `wall_mid_max` | 95.74 MPa | 95.61 MPa | ≤ 0.001 % |
| `fin_mid_max` | 77.40 MPa | 79.56 MPa | ≤ 0.004 % |
| `overall_max` | 301.48 MPa | 344.15 MPa | ≤ 0.002 % |
| `corner_max` (핀 폭 안) | 202.92 MPa | 279.04 MPa | ≤ 0.002 % |
| `bore_radial_um` | 65.57 | 65.54 | ≤ 0.007 % |
| `fin_end_axial_um` | 77.69 | 77.65 | ≤ 0.004 % |

### 4.2 P1·P2 요약 (평균 응력, MPa; 괄호는 비평균)

| case | 끝면 국부 크기 | `overall_max` (위치 x, y, z) | `corner_max` | `fillet_mid_max` | `wall_mid_max` |
|---|---|---|---|---|---|
| P1_1.25 | 1.25 | 301.5 (352.3) at 39.95, −2.00, 100 | 202.9 | 85.7 | 95.74 |
| P1_0.625 | 0.625 | 344.1 (435.1) at 39.97, −1.58, 100 | 279.0 | 87.5 | 95.61 |
| P2_0.625 | 0.625 | 349.0 (648.5) at 39.94, −2.18, 0 | 221.7 | 86.5 | 95.52 |
| P2_0.3125 | 0.3125 | 368.7 (1036.5) at 40.00, 0.00, 100 | 368.7 | 87.0 | 95.48 |
| P2_0.156 | 0.156 | 715.5 (1739.9) at 40.00, 0.00, 100 | 715.5 | 87.4 | 95.50 |

- 비평균 최대는 모두 핀 뿌리 모서리(39.987, ±1, 끝면)다.
- Mechanical 결과 객체의 최대값(평균·비평균)과 위 값이 모두 같다(`A_static_results.json`의 `mechanical`).
- P2_0.625에서 최대가 z = 0에서 잡힌 것은 양끝을 같은 Bias로 세분화했기 때문이다(양끝 대칭).
- 그래프: `images/A_P2_refinement.png`. Path: `images/A_path_A.png`, `A_path_B.png`, `A_path_C.png`.

### 4.3 안전율
수렴한 값만 계산한다(TASK.md 4절). 벽 중앙 95.5~95.7 MPa → 276 / 95.7 ≈ 2.9(실험 09와 같음). 필렛 없는 핀 뿌리 길이 중앙부 87.4 MPa → 3.2. **끝면 모서리는 발산하므로 "평가하지 못함"**이다. 끝면 값은 메시 2단계부터 항복강도 276 MPa를 넘지만(평균 301~716 MPa), 특이점 값이라 판정에 쓰지 않는다.

## 5. 바꾼 설정과 이유 (해석 조건은 바꾸지 않음)

1. **솔버 단위를 N·mm로 명시했다.** 이 노트북의 Mechanical은 기본이 m·Pa여서, 첫 실행에서 실험 09 APDL 조각의 위치 선택(z = 50 mm 등)이 비고 값이 0으로 나왔다. 전체 최대(301.48, 344.15 MPa)와 절점 수는 그때도 같았다. `A_mech_static.py`에서 `SolverUnitSystem = ConsistentNMM`으로 고친 뒤 다시 풀었다.
2. **P2는 WORK_A 4절의 방법 b(MultiZone 유지 + Bias)로 했다.**
   - 구 영향 범위만 걸면(시험 실행 P2a, 절점 18,693) MultiZone이 **세분화된 단면을 길이 전체로 쓸어** 복사하고, 길이 방향은 2.5 mm 그대로였다. 최대도 세분화하지 않은 z = 0 끝에서 잡혔다(304.3 MPa). 그림 `images/A_P2trial_nobias_*`, 로그 `results/A_mech_log_P2a.txt`. 이 시험 결과는 표에 넣지 않았다.
   - 방법 a(사면체)는 쓰지 않았다. 1.25 mm 2차 사면체만으로도 조각당 약 6만 절점이 예상돼 한도에 걸린다.
   - 그래서 구 영향 범위(단면 세분화)는 그대로 두고, 길이 방향 40칸에 **양끝으로 몰리는 Bias**(`BiasType` "o_ooo_ooooo_ooo_o")를 걸었다. Bias 크기는 끝면 요소 길이가 국부 크기와 같도록 정했다(10.03 / 26.08 / 63.63). 메시만 만든 확인(`results/A_mech_log_P2probe.txt`)에서 끝면 요소 길이가 0.625 / 0.3125 / 0.156 mm임을 확인했다.
   - 그 대가로 길이 중앙 요소가 길어졌다(0.156 단계에서 약 10 mm). 그래도 `wall_mid_max`는 95.48~95.52 MPa로 P1(95.74)과 0.25 % 차이다(WORK_A 4절 "95.7 MPa 근처" 확인).
3. **길이 중앙 평면(z = 50)의 허용 오차를 0.01 mm로 넓혔다(덤프로 계산하는 값만).** Bias 메시에서 z = 50 절점 평면이 49.998 mm에 생겨, 실험 09 허용 오차 0.001 mm로는 P2_0.625의 벽 중앙·핀 중앙·반경 변위가 0으로 나왔다. 실험 09 APDL 조각 값은 그대로 `A_static_results.json`에 남겼다(P2_0.625는 해당 값 0).
4. **`fillet_max_2to98` 열을 추가했다.** TASK.md 정의 `fillet_max`(z ≤ 98)는 **반대쪽 고정 끝 z = 0도 포함**한다. 그래서 필렛 없는 모델에서는 최대가 z = 0에서 잡혔다(P1: 202.9 / 269.4 MPa). TASK 정의 값은 그대로 두고, 양끝을 뺀 2 ≤ z ≤ 98 값을 새 이름으로 추가했다(189.6 MPa at z = 2.5 / 174.5 MPa at z = 97.5 등). 이 값도 끝면 영향(끝면에서 2.5 mm)이 남아 있다.

## 6. 추출 방법

- 실험 09 APDL 조각은 **한 줄도 바꾸지 않고** 그대로 썼다(`exp09_static.csv`). 확인표는 이 값과 비교했다.
- 새 값(TASK.md 2.2)은 같은 명령 조각에 덧붙인 덤프로 계산했다(`A_make_tables.py`).
  - `A_nodes.csv`: 모든 절점의 좌표, 평균 SEQV, 반경·축 변위(`*VGET`)
  - `A_presol.txt`: `PRESOL,S,PRIN` 요소 절점 응력. 절점마다 그 절점을 쓰는 요소 값의 최대 = 비평균 값(`_unavg`). PRESOL은 2차 요소의 꼭짓점 절점만 출력한다.
  - Path A·B·C: `PATH`/`PDEF`(AVG, NOAV)/`PAGET`(문제 해결 문서 7절: 절점 루프 대신 PATH). 점이 메시 밖에 떨어진 경우(값 0)는 없었다.
- 덤프의 절점 수가 메시 절점의 2배인 것은 순환 대칭 정적 해석에서 솔버가 조각을 복제하기 때문이다(실험 09와 같음). 복제 절점은 결과에 영향을 주지 않았다(확인표 일치).

## 7. 문제와 해결

| 문제 | 해결 |
|---|---|
| 첫 P1 실행에서 벽 중앙·변위·Path 값이 0 | Mechanical 기본 단위가 m·Pa. 솔버 단위를 N·mm로 명시 |
| P2에서 구 영향 범위가 길이 방향에 안 들어감 | MultiZone 쓸기 특성. 양끝 Bias 추가(5절 2) |
| `BiasType` 이름을 몰라 시도 | 메시만 만드는 시험 실행에서 이름 목록 확인: "o_o_ooo_ooooo", "o_ooo_ooooo_ooo_o", "ooooo_ooo_o_o", "ooooo_ooo_o_ooo_ooooo". 한쪽 Bias 두 종류는 쓸기가 깨져 절점 평면이 수천 개로 늘었고, "o_ooo_ooooo_ooo_o"가 양끝을 촘촘하게 했다 |
| 메시지 `Invalid "Geometry"`, 주기 경계 hard sizing 경고 | 실험 09와 같은 메시지. 계산·결과 정상(RUN COMPLETED, 확인표 일치) |
| solve.out 경고 "Some entities requested in the *VGET were undefined" | 덤프 배열을 최대 절점 번호까지 잡아 빈 번호가 생긴 것. NSEL 상태로 걸렀다 |

## 8. B(재필)에게 전달할 것

1. TASK.md `fillet_max`(z ≤ 98)는 z = 0 끝을 포함한다. 필렛 모델에서도 같은 문제가 생기니 `fillet_max_2to98`(또는 끝면에서 일정 거리 이상)을 같이 보면 좋겠다.
2. 이 노트북은 Mechanical 단위가 기본 m·Pa였다. B 노트북도 솔버 단위를 확인하면 좋겠다(`A_mech_static.py`의 단위 설정 3줄을 그대로 쓰면 된다).
3. 필렛 없는 핀 뿌리 선의 길이 중앙부 기준값: `fillet_mid_max` ≈ 87 MPa(87.0 → 87.4 MPa, 수렴). 필렛 결과와 비교할 기준이다.

## 9. 파일과 재현

| 파일 | 내용 |
|---|---|
| `scripts/A_wb_static.wbjn`, `A_mech_static.py`, `A_run.ps1` | 실험 09 `wb_static_exp09.wbjn`, `mech_static_exp09.py`, `run_p8.ps1` 복사본 |
| `scripts/A_make_tables.py` | 덤프 → 표·Path·그래프 |
| `results/A_corner_refinement.csv` | TASK.md 6절 열(+ `_unavg`, `fillet_max_2to98`, 메시 정보) |
| `results/A_check_exp09.csv` | P1 확인표 |
| `results/A_path_A.csv`, `A_path_B.csv`, `A_path_C.csv` | Path (P1 두 단계, P2 세 단계) |
| `results/A_static_results.json`, `A_mech_log_*.txt` | 단계별 메타데이터·Mechanical 결과·로그 |
| `images/A_*` | P1(1.25 mm)·P2(0.156 mm) 응력·Structural Error·메시 그림, Path·세분화 그래프 |

```powershell
$s = "$env:USERPROFILE\Desktop\fin-housing-cae\Experiment_10_Stress_Concentration\scripts"
powershell -File "$s\A_run.ps1" -Run P1 -Cases P1_0.625,P1_1.25
powershell -File "$s\A_run.ps1" -Run P2 -Cases P2_0.625,P2_0.3125,P2_0.156 -SphereR 3,3,3 -Bias o_ooo_ooooo_ooo_o
python "$s\A_make_tables.py"
```
덤프(수십 MB)는 `wb_project/A/dumps/`에 있고 저장소에 올리지 않는다.
