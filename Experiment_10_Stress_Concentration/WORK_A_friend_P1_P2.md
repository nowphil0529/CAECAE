# 실험 10 분담 A (친구 노트북): P1·P2, 필렛 없는 모델

`TASK.md`가 기준 문서다. 이 문서는 두 노트북으로 나눠 할 때 **노트북 A가 할 일과 순서**만 정리한다. 조건, 추출값 정의, 판단 기준은 `TASK.md`를 따른다. 어긋나면 `TASK.md`가 맞다.

| 노트북 | 형상 | 작업 | 문서 |
|---|---|---|---|
| **A (친구)** | **필렛 없음** (실험 09 형상 그대로) | **P1 Path·Structural Error, P2 모서리 국부 세분화** | **이 문서** |
| B (재필) | 필렛 R1 | P4b → P3 → P4 | `WORK_B_jaephil_P3_P4.md` |

예상 시간은 **약 2~3시간**이다(계산 15~20분, 나머지는 스크립트 수정과 확인).

---

## 0. 시작 전 (10분)

```powershell
git fetch origin
git checkout exp10
git pull origin exp10
```

- `docs/03_troubleshooting.md`를 읽는다. 사용자 이름에 한글이 있으면 TEMP/TMP를 ASCII 경로로 바꿔야 한다.
- 실험 09 결과 파일(.rst, wb_project)은 저장소에 없다. P1에서 다시 푼다.
- 다른 큰 계산(Fluent 등)은 돌리지 않는다. CPU를 같이 쓰면 둘 다 느려진다.

## 1. 충돌 안 나게 하는 규칙 (두 노트북 공통)

- **A가 만들고 고치는 파일만** 커밋한다. B의 파일과 `TASK.md`는 고치지 않는다. 고칠 점이 있으면 B에게 말한다.

  | 종류 | A의 파일 이름 |
  |---|---|
  | 스크립트 | `scripts/A_*` (예: `A_wb_static.wbjn`, `A_mech_static.py`, `A_run.ps1`, `A_make_tables.py`) |
  | 결과 | `results/A_*` (예: `A_path_A.csv`, `A_path_B.csv`, `A_path_C.csv`, `A_corner_refinement.csv`) |
  | 그림 | `images/A_*` |
  | 메모 | `A_notes.md` (결과 요약, 문제와 해결, 바꾼 조건과 이유) |
  | Workbench 프로젝트 | `wb_project/A/` (저장소에 올리지 않음) |

- 푸시 전에는 항상 `git pull --rebase origin exp10`을 먼저 한다. 그다음 `git push origin exp10`.
- 최종 `results/corner_refinement.csv`와 `Experiment_10_Report.md`는 **B가 A·B 결과를 합쳐서** 만든다. A는 `A_corner_refinement.csv`와 `A_notes.md`까지만 만든다.
- ANSYS 결과 파일(.rst, .mechdb, .db), `wb_project/`, `logs/`는 올리지 않는다.

## 2. 스크립트 준비 (40~60분)

실험 09 스크립트를 복사해서 고친다. 형상 스크립트는 고치지 않는다.

| 복사 원본 (`Experiment_09_Workbench_Cyclic/scripts/`) | 복사본 | 고칠 것 |
|---|---|---|
| `sc_sector_geometry.py`, `wb_geometry_exp09.wbjn` | 고치지 않음 | 실험 09 형상 `sector_H30_t2_N24.stp`를 그대로 쓴다. 파일이 없으면 이 두 개로 만든다 |
| `wb_static_exp09.wbjn` | `A_wb_static.wbjn` | 프로젝트 위치를 `wb_project/A/`, 결과 폴더를 실험 10으로 |
| `mech_static_exp09.py` | `A_mech_static.py` | 아래 2.1~2.3 |
| `run_p8.ps1` | `A_run.ps1` | 경로만 |
| `make_static.py` | `A_make_tables.py` | `A_corner_refinement.csv`, Path CSV·그래프 |

### 2.1 추출값 (APDL 명령 조각 하나로)
- 실험 09 조각(`mech_static_exp09.py` 73~117행)을 그대로 두고 `TASK.md` 2.2절의 새 값을 덧붙인다.
- A가 채울 열: `overall_max(+x,y,z)`, `corner_max`, `end_section_max`, `wall_mid_max`, `wall_mid_between_fins`, `fin_mid_max`, `bore_radial_um`, `wall_end_axial_um`, `fin_end_axial_um`.
- 필렛 열(`fillet_*`)은 필렛이 없으니 **핀 뿌리 선**(r = 40 mm, |y| = 1 mm)의 값으로 채운다. 길이 중앙부 z = 30~70 최대, z ≤ 98 최대와 그 z 위치를 넣는다. B의 필렛 결과와 비교하는 기준이 된다.
- averaged 값과 unaveraged 값을 둘 다 뽑는다. unaveraged는 열 이름 끝에 `_unavg`를 붙인다.

### 2.2 Path (같은 APDL 조각에서 절점을 골라 정렬해 CSV로)
좌표: 핀 중심이 +x축(θ = 0), 핀 옆면은 y = ±1 mm, 길이는 z = 0~100 mm.

| Path | 위치 | 절점 고르기 |
|---|---|---|
| A | z = 50, y = 0, x = 36 → 70 mm | `NSEL` z = 50, y = 0, x 범위. x 순 정렬 |
| B | 핀 뿌리 선 x = √(40² − 1²) = 39.987 mm, y = +1 mm, z = 50 → 100 | z 순 정렬 |
| C | r = 38 mm, θ = 7.5°(x = 37.674, y = 4.960 mm), z = 50 → 100 | 원통 좌표로 r = 38, θ = 7.5°, z 순 정렬 |

- 절점이 그 선 위에 정확히 없으면 허용 오차(`E8TL`)를 조금 넓히고, 그렇게 했다고 기록한다.
- 수업 자료처럼 Mechanical의 Path 그림이 필요하면 Path B 하나만 Mechanical Path 객체로 만들어 캡처한다.

### 2.3 그림
- Structural Error 1장, Unaveraged von Mises 모서리 확대 1장, Path A·B·C 그래프. 실험 09의 `hide_date()`를 쓴다.
- 그래프에는 데이터만 그린다. 기준선, 음영, 꾸민 제목은 넣지 않는다.

## 3. P1 실행 (계산 약 5분)

- 메시 1.25 mm(기본)와 0.625 mm 두 단계를 **한 세션에서** 푼다. 실험 09 P8은 3단계에 3.5분이 걸렸다.
- **확인 (값이 다르면 멈추고 설정부터 본다)**

  | 값 | 1.25 mm | 0.625 mm |
  |---|---|---|
  | 절점 | 16,005 | 53,201 |
  | `wall_mid_max` | 95.74 MPa | 95.61 MPa |
  | `fin_mid_max` | 77.40 MPa | 79.56 MPa |
  | `overall_max` | 301.5 MPa | 344.1 MPa |
  | `bore_radial_um` | 65.57 | 65.54 |
  | `fin_end_axial_um` | 77.69 | 77.65 |

- 확인되면 Path CSV, 그래프, 그림을 만들어 커밋하고 푸시한다. 그리고 중간 보고한다.

## 4. P2 실행 (계산 약 10분)

> P2는 수렴값을 얻는 단계가 아니다. 날카로운 모서리는 요소를 줄이면 응력이 계속 커지는 것이 정상이다. 이 단계에서는 그 현상을 확인해 **특이점의 증거**로 쓴다.

- 전체는 1.25 mm로 두고, 모서리 한 곳만 세분화한다.
  - 위치: x = 39.987, y = +1, z = 100 mm
  - Mechanical에서 이 점에 좌표계를 하나 만들고, Sizing → Sphere of Influence의 중심으로 쓴다.
- 요소 크기는 0.625 → 0.3125 → 0.156 mm 3단계, 구 반지름은 3 mm로 시작한다.
  - 처음부터 크게 잡으면 절점 한도(64,000)에 걸려 다시 돌려야 한다. 그래서 작게 시작한다.
  - 한도에 걸리면 반지름을 줄이고, 그 값을 기록한다.
- **MultiZone 주의**
  - 실험 09 메시는 MultiZone, 즉 단면을 z 방향으로 쓸어 만드는 방식이다. 이 방식에서는 구 영역 세분화가 무시될 수 있다.
  - 3단계 절점 수가 거의 같으면 무시된 것이다. 그때는 둘 중 하나를 고르고 그대로 기록한다.
    - 방법 a: Patch Conforming 사면체로 바꾼다.
    - 방법 b: MultiZone을 유지하고, 모서리로 몰리는 Bias를 핀 두께·벽 모서리 분할과 축 방향 분할에 건다.
  - 메시 방법을 바꾸면 기본 1.25 mm도 같은 방법으로 다시 풀어, `wall_mid_max`가 95.7 MPa 근처인지 확인한다.
- 결과: 요소 크기 vs `overall_max`(와 위치), `corner_max`, `end_section_max`, `wall_mid_max`의 표와 그래프.
- 판단(`TASK.md` 4절): 계속 커지고 변화량이 줄지 않으면 "특이점"이다.

## 5. 마무리 (20~30분)

- `results/A_corner_refinement.csv`
  - 열은 `TASK.md` 6절과 같고, `case`는 `P1_1.25`, `P1_0.625`, `P2_0.625`, `P2_0.3125`, `P2_0.156`으로 쓴다.
  - `constraint`는 `fixed`, `fillet_R_mm`은 0이다.
- `A_notes.md`에 적을 것:
  - 메시 방법과 요소 종류(SOLID186 육면체 또는 사면체)
  - 절점 수와 구 반지름
  - 바꾼 조건과 그 이유
  - 겪은 문제와 해결
  - P1·P2의 결론 한두 문장
- 커밋, `git pull --rebase origin exp10`, `git push origin exp10`의 순서로 올린 뒤 B에게 끝났다고 알린다.

## 6. 중간 보고 시점

1. P1 확인표(3절)가 실험 09와 맞았는지
2. P1 Path와 그림
3. P2 첫 단계 절점 수 (국부 세분화가 실제로 들어갔는지)
4. P2 3단계 결과
