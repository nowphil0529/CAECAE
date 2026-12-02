# 실험 10 분담 B (재필 노트북): P4b·P3·P4, 필렛 R1 모델

`TASK.md`가 기준 문서다. 이 문서는 두 노트북으로 나눠 할 때 **노트북 B가 할 일과 순서**만 정리한다. 조건, 추출값 정의, 판단 기준은 `TASK.md`를 따른다. 어긋나면 `TASK.md`가 맞다.

| 노트북 | 형상 | 작업 | 문서 |
|---|---|---|---|
| A (친구) | 필렛 없음 | P1, P2 | `WORK_A_friend_P1_P2.md` |
| **B (재필)** | **필렛 R1** | **P4b → P3 → P4, 마지막에 A·B 결과 합치기와 보고서** | **이 문서** |

예상 시간은 **약 2.5~3.5시간**이다(계산 20~30분, 나머지는 스크립트 수정, 확인, 보고서).

---

## 0. 시작 전 (10분)

```powershell
git fetch origin
git checkout exp10
git pull origin exp10
```

- 이 노트북은 사용자 이름이 한글이다. 라이선스용 TEMP/TMP는 `C:\cfdwork\tmp`로 둔다(실험 09와 같음).
- 실험 02b Fluent 계산은 멈춰 둔 상태다. **실험 10이 끝날 때까지 다시 돌리지 않는다.**
- 지금 `main`에서 작업 중이면 커밋하지 않은 파일이 있는지 먼저 확인한다(`git status`). 로컬에 있는 `Experiment_10_Stress_Concentration/TASK.md` 사본은 `exp10`의 것과 같다.

## 1. 충돌 안 나게 하는 규칙 (두 노트북 공통)

- **B가 만들고 고치는 파일만** 커밋한다. A의 파일은 고치지 않는다.

  | 종류 | B의 파일 이름 |
  |---|---|
  | 스크립트 | `scripts/B_*` (예: `B_sc_sector_fillet.py`, `B_wb_geometry.wbjn`, `B_wb_static.wbjn`, `B_mech_static.py`, `B_run.ps1`, `B_make_tables.py`) |
  | 결과 | `results/B_*` (예: `B_corner_refinement.csv`) |
  | 그림 | `images/B_*` |
  | 메모 | `B_notes.md` |
  | Workbench 프로젝트 | `wb_project/B/` (저장소에 올리지 않음) |

- 푸시 전에는 항상 `git pull --rebase origin exp10`을 먼저 한다. 그다음 `git push origin exp10`.
- 마지막 합치기 단계(7절)에서만 공용 파일 `results/corner_refinement.csv`와 `Experiment_10_Report.md`를 만든다.
- ANSYS 결과 파일(.rst, .mechdb, .db), `wb_project/`, `logs/`는 올리지 않는다.

## 2. 형상: 필렛 R1 조각 (30~45분)

`sc_sector_geometry.py`를 `B_sc_sector_fillet.py`로 복사해서 고친다. 순서는 다음과 같다.

1. 실험 09와 같게 벽 조각과 핀을 만들고 합친다.
2. **필렛 추가**: 핀 뿌리 모서리 두 줄(r = 40 mm, y = ±1 mm, 길이 100 mm인 직선 모서리)에 반지름 R을 준다.
   - 모서리는 "길이 100 mm 직선이면서 끝점의 x ≈ 39.987, |y| ≈ 1 mm"인 것으로 고른다.
3. **끝면 호 새기기**: `d = asin((t/2 + R) / (ROUT + R))`. R1이면 2.796°이고, 접점은 |y| ≈ 1.95 mm다.
4. 저장: `sector_H30_t2_N24_R1.stp`. 파라미터 파일에 R을 추가한다("H,t,N,R").
5. **확인 (로그로, 하나라도 다르면 해석하지 않고 형상부터 고친다)**
   - 끝면: 양끝 각각 벽 1개, 핀 1개 (합계 벽 2개, 핀 2개)
   - 벽 끝면 면적 39.94 mm² (실험 09와 같음)
   - 핀 끝면 면적 60.42 mm² ± 0.02 (R1)
   - 부피: 실험 09 조각보다 필렛 단면 2 × 0.195 mm² × 100 mm = 39.0 mm³ 많아야 한다
   - 필렛 면: 반지름 R인 원통면 2개

SpaceClaim이 아무 출력 없이 꺼지면 한 번 더 돌린다(실험 09 P8-2에서 다시 돌리니 됐다). 두 번째도 실패하면 로그와 함께 보고한다.

## 3. Workbench: 메시 하나에 해석 세 개

`wb_static_exp09.wbjn`과 `mech_static_exp09.py`를 `B_wb_static.wbjn`, `B_mech_static.py`로 복사해서 고친다.

- 프로젝트 위치는 `wb_project/B/`다.
- Engineering Data, Geometry, Model을 **공유하는 Static Structural 3개**를 만든다. 셋 다 같은 메시를 쓰고 구속만 다르다.

  | 해석 | 구속 (원통 좌표계, 실험 09의 `cs`) | 대상 |
  |---|---|---|
  | `S_fixed` (P3) | Fixed Support | 벽 끝면 2개 (r ≤ 40) |
  | `S_relaxed` (P4) | Displacement: Y(θ) = 0, Z = 0, X(반경) 자유 | 벽 끝면 2개 (실험 09 P8-2 코드, 234~243행) |
  | `S_one_end` (P4b) | Displacement: Y(θ) = 0, Z = 0, X 자유 | **z = 0 벽 끝면 1개만** |

  핀 끝면과 필렛 단면은 세 해석 모두 자유다.
- **메시**
  - MultiZone은 그대로 쓴다. 필렛은 z 방향으로 일정한 단면이라 쓸어 만들 수 있다.
  - 실험 09의 모서리 분할(축 방향, 두께, 벽)은 기본 메시(1.25 mm)로 둔다.
  - 필렛 호 모서리(끝면 위 호, 길이 약 1.5 mm)에 분할 수를 걸어 필렛 면 요소 크기를 R/2 → R/4 → R/8(0.5 → 0.25 → 0.125 mm)로 바꾼다.
  - 축 방향은 굵게 두되, 끝면 근처만 잘게 하려면 축 방향 모서리에 양끝으로 몰리는 Bias를 건다. 실제로 쓴 값은 기록한다.
  - 절점 한도는 64,000이다. 넘으면 축 방향 분할부터 줄이고 기록한다.
- **필렛 면 Named Selection** `FILLET`(반지름 R인 원통면 2개)을 만든다. Mechanical이 이것을 솔버 component로 넘기므로, APDL 조각에서 `CMSEL,S,FILLET`으로 쓴다.
- **추출**: 실험 09 APDL 조각(73~117행) 뒤에 `TASK.md` 2.2절의 새 값을 덧붙여 한 번에 CSV로 쓴다.
  - `fillet_mid_max`: `CMSEL,S,FILLET` 후 z 30~70
  - `fillet_max`, `fillet_max_z`: `CMSEL,S,FILLET` 후 z ≤ 98
  - `wall_end_axial_um`: z = 100, r ≤ 40 절점의 UZ
  - averaged와 unaveraged(`_unavg`)를 둘 다 뽑는다.

## 4. 실행 순서 (계산 20~30분)

### 4.1 P4b 먼저: R/4 한 단계 (`S_one_end`)
가장 짧고, 핵심 결론을 가장 먼저 정한다. 아래 기준과 다르면 **구속 설정 오류**이므로 멈추고 고친다.

| 값 | 기준 (이론) |
|---|---|
| 응력 (끝면 근처 제외) | ≈ 0 MPa |
| `bore_radial_um` | 42.4 μm |
| `wall_end_axial_um`, `fin_end_axial_um` | 117.7 μm |

맞으면 커밋·푸시하고 중간 보고한다. 이론과 다르게 나오면 R/8도 돌려 본다.

### 4.2 P3·P4: R/2, R/4, R/8 세 단계
메시 단계마다 `S_fixed`와 `S_relaxed`를 같이 푼다(`S_one_end`는 4.1에서 끝났으므로 빼도 된다). 확인할 것은 다음과 같다.

| 확인 | 기준 |
|---|---|
| `wall_mid_max` (S_fixed) | 95.7 MPa 근처. 필렛이 대표 응력을 바꾸지 않아야 정상 |
| `wall_mid_max` (S_relaxed) | ≈ 81.1 MPa (σz = −EαΔT) |
| `fillet_mid_max` | 수렴하는가 (마지막 두 단계 차이 ≤ 2 %, 변화량 감소). **형상 응력집중의 판정값** |
| `fillet_max_z` | 98 mm 부근이면 끝면 영향이므로 판정에 쓰지 않는다 |
| `corner_max`, `end_section_max` | 여전히 발산하는가 (구속 특이점) |

- 수렴한 값이 있으면 항복강도 276 MPa 대비 안전율을 계산한다. 넘어도 그대로 보고한다.
- 강체 운동 경고나 pivot 경고는 로그에 남긴다.

## 5. 결과 파일

- `results/B_corner_refinement.csv`
  - 열은 `TASK.md` 6절과 같다.
  - `case`: `P4b_R1_R/4`, `P3_R1_R/2`, `P3_R1_R/4`, `P3_R1_R/8`, `P4_R1_R/2`, `P4_R1_R/4`, `P4_R1_R/8`
  - `constraint`: `fixed`, `relaxed`, `one_end`
- `images/B_*`: 필렛 형상(단면 확대), 필렛 응력 분포(S_fixed, R/8), P4b 변형 1장, 수렴 그래프(요소 크기 vs `fillet_mid_max`, `corner_max`)
- `B_notes.md`: 메시 설정(분할 수, Bias, 절점), 형상 확인 로그 값, 바꾼 조건과 이유, 문제와 해결

## 6. 중간 보고 시점

1. 형상 확인 (끝면 개수, 면적, 부피)
2. P4b 결과 vs 이론
3. P3·P4 첫 단계(R/2) 절점 수와 `wall_mid_max`
4. P3·P4 세 단계 결과와 수렴 판단

## 7. 합치기와 보고서 (A가 끝난 뒤, 40~60분)

1. `git pull --rebase origin exp10`으로 A의 결과(`results/A_*`, `A_notes.md`)를 받는다.
2. `results/corner_refinement.csv`에 A와 B의 CSV를 열 그대로 이어 붙인다. `B_make_tables.py`에서 한다.
3. 그래프 1장: 요소 크기 vs 응력.
   - A의 P2 `overall_max`(필렛 없음)
   - B의 P3 `fillet_mid_max`, `corner_max`
   - B의 P4 `corner_max`
   - 데이터만 그린다.
4. `Experiment_10_Report.md`: 목적, 조건, 결과 표, 판단, 한계, 문제와 해결. A·B 메모를 바탕으로 쓴다.
5. 보고서 5.4절에 넣을 문장은 `TASK.md` 7절에서 결과에 맞는 것을 고른다.
6. 커밋, `git pull --rebase`, `git push origin exp10`.

## 8. 두 노트북 일정 (예시)

| 시간 | A (친구) | B (재필) |
|---|---|---|
| 0:00~1:00 | 스크립트 준비 | 필렛 형상 + 확인 |
| 1:00~1:30 | P1 실행·확인·푸시 | Workbench 스크립트, P4b 실행·확인·푸시 |
| 1:30~2:30 | P2 실행·확인 | P3·P4 실행·확인 |
| 2:30~3:00 | 정리·푸시, B에게 알림 | 정리·푸시 |
| 3:00~3:45 | — | 합치기, 그래프, 보고서, 최종 푸시 |
