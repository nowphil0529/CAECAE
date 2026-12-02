# 실험 10 분담 B 메모 (재필 노트북): P4b · P3 · P4, 필렛 R1

작성 2026-12-03. ANSYS Student 2026 R1. 원본 숫자는 `results/B_static_results.json`, 표는 `results/B_corner_refinement.csv`.

## 1. 결과 요약

| 단계 | 필렛 요소 크기 | 절점 (메시) | `fillet_mid_max` | `wall_mid_max` | `corner_max` | `end_section_max` | `fillet_max` (z) |
|---|---|---|---|---|---|---|---|
| P3 fixed | R/2 = 0.5 mm | 23,018 | 89.64 | 95.51 | 280.7 | 280.7 | 266.5 (z 0) |
| P3 fixed | R/3 = 0.333 mm | 31,814 | 90.99 | 95.50 | 277.8 | 310.6 | 310.6 (z 0) |
| P3 fixed | R/4 = 0.25 mm | 40,693 | **91.12** | 95.48 | 284.9 | 309.4 | 309.4 (z 0) |
| P4 relaxed | R/2 | 23,018 | 88.06 | 87.81 | 229.8 | 240.1 | 240.1 (z 0) |
| P4 relaxed | R/3 | 31,814 | 89.86 | 87.81 | 226.9 | 248.2 | 239.2 (z 0) |
| P4 relaxed | R/4 | 40,693 | **89.86** | 87.80 | 244.5 | 244.5 | 228.4 (z 0) |

단위 MPa, 평균(averaged) von Mises. 비평균 값과 변위는 CSV에 있다.

**판단 (TASK 4절 기준)**

- **필렛 중앙부(z = 30~70 mm)는 수렴했다.**
  - fixed: 89.64 → 90.99 → 91.12 MPa. 변화 +1.51 % → +0.14 %로 줄어든다. 안전율 276 / 91.1 = **3.03**.
  - relaxed: 88.06 → 89.86 → 89.86 MPa. 변화 +2.04 % → +0.01 %. 안전율 276 / 89.9 = **3.07**.
- **대표 응력 `wall_mid_max`(fixed)는 95.5 MPa**로 실험 09의 95.7 MPa와 0.2 % 차이다. 필렛이 대표 응력을 바꾸지 않았다.
- **끝면 값(`corner_max`, `end_section_max`)은 "평가하지 못함"이다.**
  - fixed corner 280.7 → 277.8 → 284.9, end section 280.7 → 310.6 → 309.4 MPa. 수렴도 아니고, 계속 커지는 발산 모양도 아니다.
  - 이유: 이번 세분화는 끝면 위의 단면(r, θ 방향)만 줄였다. 축 방향 요소 길이는 세 단계 모두 5 mm(100 mm / 20)로 같아서, 끝면(z = 0, 100) 바로 옆의 응력 기울기를 풀지 못한다. 이 값으로는 특이점인지 판정할 수 없다. 끝면 특이점의 증거는 A의 P2(모서리 국부 세분화)를 쓴다.
- `fillet_max`(TASK 정의, z ≤ 98 mm)는 모든 경우 z = 0 끝면에서 잡혔다. TASK 3절 (b)에 따라 끝면 구속의 영향으로 보고 판정에 쓰지 않는다. 참고로 z = 2~98 mm 범위의 최대는 fixed 120~125 MPa(z = 95), relaxed 137~139 MPa(z = 5 또는 95)로 역시 끝면에서 요소 1개 거리다.
- relaxed의 `wall_mid_max` 87.8 MPa는 지시서의 예상값 81.1 MPa보다 8 % 크다. 설정 오류가 아님을 다음으로 확인했다.
  - 81.1 MPa(σz = −EαΔT)는 **핀 없는 원통**의 해다. 같은 원통 좌표계 구속을 쓴 P4b가 이론과 0.1 % 안에서 맞았으므로 구속·좌표계 설정은 맞다.
  - R/2 메시에서 벽 중앙(r = 38 mm, θ = 7.5°, z = 50 mm)의 성분을 뽑았다(원통 좌표계).
    - relaxed: σr = −0.007, σθ = **+24.26**, σz = −69.71 MPa
    - fixed: σr = −0.014, σθ = +17.98, σz = −80.09 MPa
  - 즉 핀이 붙은 조각은 균일한 σz 상태가 아니고 원주 방향 인장이 생긴다. 그래서 원통 값과 다르다.
  - 핀 중앙(r = 55 mm) σz도 뽑으려 했으나 APDL `*GET`이 0을 돌려주어(경고 "*GET is listing an unprocessed ...") 쓰지 않는다.
- **P4b(한쪽 끝만 Z·θ 고정)는 이론과 맞았다.** 최대 응력 0.049 MPa(≈ 0), 안쪽 면 반경 변위 42.36 μm(이론 42.4), z = 100 벽 끝면·핀 끝면 축 변위 117.67 μm(이론 117.7).

## 2. 형상 (`scripts/B_sc_sector_fillet.py`)

- 실험 09 조각(H30, t2, N24, 15°)에 핀 양쪽 뿌리 R1 필렛. 필렛 원 중심 (40.95119, ±2.00000) mm, 벽 접점 |y| = 1.95122 mm.
- 끝면 호: d = asin((t/2 + R)/(ROUT + R)) = 2.7960°.
- 확인 로그(`logs/B_sc_geometry_log.txt`)
  - 끝면: 양끝 각각 2개(벽 1, 핀 1)
  - 면적(SpaceClaim, 정확한 B-rep 값): 벽 39.7935 mm², 핀 60.3982 mm²
  - 부피 1.001917×10⁻⁵ m³, 필렛으로 늘어난 부피 38.99 mm³(조각 1개, 양쪽). 24핀 전체 질량 649.24 g, 필렛 추가분 2.53 g
- **면적 확인 기준을 바꿨다.**
  - TASK의 기준값(벽 39.94, 핀 60.03 + 필렛 단면)은 실험 09 Mechanical 로그의 면적이다. Mechanical의 `GeoFace.Area`는 화면용 삼각형 분할에서 계산한 근사값이라 정확한 값이 아니다(같은 모델에서 Mechanical은 벽 40.0062, 핀 61.0453 mm²를 보고한다. 필렛 면 하나도 원호를 현 하나로 잘라 137.9 mm²로 나온다).
  - 정확한 값: 벽 = ½ · (15° in rad) · (40² − 36²) = 39.7935 mm². 핀 = ∫(70 − √(1600 − y²))dy (|y| ≤ 1) + 필렛 단면 2개 = 60.0083 + 2 × 0.1950 = 60.398 mm². SpaceClaim 값이 둘 다 맞다.
  - 그래서 스크립트는 SpaceClaim 로그의 면적을 정확한 값과 ±0.02 mm²로 비교하고, Mechanical 면적은 로그에만 남긴다.

## 3. 메시: 실험 09에서 바꾼 것과 이유

| 항목 | 실험 09 | P4b (B) | P3·P4 (B, 최종) |
|---|---|---|---|
| 방법 | MultiZone | MultiZone | MultiZone |
| 표면 메시 방법 | 기본 | 기본 | Program Controlled (`SurfaceMeshMethod = 0`) |
| 축 방향 분할 (100 mm 모서리, hard) | 40 | 40 | **20** |
| 벽 두께 분할 (4 mm, hard) | 2 | 2 | **8** |
| 핀 두께 분할 (2 mm, hard) | 2 | 2 | **4** |
| 필렛 호 분할 (1.522 mm, hard) | 없음 | 6 | 3 / 5 / 6 |
| 필렛 영향 구 (z = 0 끝면, 반지름 R + 0.6 = 1.6 mm) | 없음 | 없음 | 요소 크기 R/2, R/3, R/4 |
| 전체 요소 크기 | 1.25 mm | 1.25 mm | 1.25 mm |
| 2차 요소 | 예 | 예 | 예 |

- **필렛 호 분할만 주면 안 된다.** 호 방향만 잘게 나뉘고 반대 방향은 그대로라 핀 안에 가늘고 긴 기둥 요소가 생겼다. 또 실험 09의 벽 두께 hard 2 분할은 필렛 아래에 2 mm × 0.1 mm 크기의 납작한 요소를 남겼다. 그래서 끝면(스윕의 시작 면)에 영향 구를 걸어 필렛 주변을 두 방향 모두 줄이고, 벽 8, 핀 두께 4로 늘렸다.
- **축 방향을 40 → 20으로 줄였다.** 단면을 잘게 나눈 만큼 절점 한도(Student 64,000절점)를 지키기 위해서다. 그 대가로 끝면 근처 축 방향 해상도가 5 mm가 되어 끝면 값은 판정하지 못했다(1절).
- **세분화 단계를 R/2, R/4, R/8에서 R/2, R/3, R/4로 바꿨다.** 이유는 4절.
- P4b는 이 변경 전의 메시(실험 09와 같은 40 / 2 / 2, 필렛 호 6분할, 18,693절점)로 풀었다. 응력이 0인 문제라 메시 영향이 없고, 변위는 이론과 맞았다.
- 절점 수: 메시 23,018 / 31,814 / 40,693. 솔버 절점은 그 2배(46,036 / 63,628 / 81,386)로 나오는데, 사이클릭 대칭 해석에서 솔버가 절점을 복제하기 때문이다. 한도는 메시 절점 기준으로 지켰다.

## 4. 문제와 해결

1. **Pave 표면 메시는 R/4, R/8에서 실패했다.**
   - 영향 구 + Pave(`SurfaceMeshMethod = 2`)는 R/2만 성공하고, 새 Workbench 세션에서 R/4·R/8은 "The current meshing options and settings cannot generate a mesh."로 실패했다.
   - 바꿔 본 것(모두 실패): 영향 구 반지름 R + 0.5 / R + 0.6, 필렛 호 분할 soft / hard, 핀 두께 분할 2 / 3 / 4, 영향 구를 핀 끝면에만 적용, 같은 세션에서 3번 다시 메시.
   - 같은 세션에서 여러 단계를 이어서 메시하면 성공하는 경우도 있었으나, 순서에 따라 결과가 달라서 쓰지 않았다.
   - Uniform(`= 1`)은 메시는 되지만 영향 구가 거의 적용되지 않는다(메시 절점 R/4 18.6k, R/8 21.9k로 R/2 수준에 머묾).
2. **Program Controlled(`= 0`)로 바꾸자 R/2, R/3, R/4는 새 세션에서 매번 성공했다.** R/5, R/6, R/8은 다음을 바꿔도 실패했다.
   - 영향 구 반지름 1.3 mm, 필렛 호 soft, 벽·필렛 모두 soft, 핀 두께 6분할
   - R/8은 성공했더라도 메시 절점이 약 76,000으로 한도를 넘는다.
   - 그래서 **R/2, R/3, R/4 세 단계**로 했다. 가장 굵은 단계와 가장 고운 단계의 크기 비는 2로, 계획(R/2 → R/8, 비 4)보다 좁다. 필렛 중앙부 값은 이 범위에서 이미 변화가 0.14 %로 줄어서 수렴 판단에는 충분하다.
   - R/2 메시는 Pave와 Program Controlled에서 절점 수와 모든 결과값이 같았다(같은 메시).
3. **메시 실패를 성공으로 잘못 읽은 문제.** Mechanical은 같은 메시지를 다시 띄우지 않아서, 새 메시지만 보면 두 번째 실패부터는 "ok"로 보였다. 메시 객체 상태(`ObjectState`가 `Solved`인지)로 판정하도록 고쳤다.
4. **메시 실패 뒤 이전 결과를 다시 읽은 문제.** 첫 시도에서 R/4·R/8 메시가 실패했는데 풀이가 진행되어, 작업 폴더에 남아 있던 R/2의 `exp10_static.csv`를 읽어 같은 값이 보고되었다. 풀기 전에 CSV를 지우고, 해석 상태가 `Done`이고 CSV가 새로 생긴 경우에만 값을 받도록 고쳤다. 그 시도의 로그는 `results/B_mech_log_p3p4_try1_solve_failed.txt`로 이름을 바꿔 남겼고, 잘못된 값은 JSON에서 지웠다. 실패한 R/8 항목도 JSON에서 지웠다(로그 `B_mech_log_p3p4_R8.txt`).
5. **Mechanical 메시지 두 개가 매번 나온다.** `Invalid "Geometry"` 오류와 "Not enough constraints appear to be applied to prevent rigid body motion" 경고다. 풀이는 정상 완료되었고(solve.out "completed"), P4b 결과가 이론과 맞으므로 결과에 영향은 없다고 판단했다. 원인은 찾지 못했다. 솔버 경고는 "Element shape checking is currently inactive"와 "out-of-core memory"뿐이다.
6. **MultiZone 속성 설정.** `SurfaceMeshMethod`와 `SourceTargetSelection`은 이 API에서 enum이 아니라 정수다(0 Program Controlled, 1 Uniform, 2 Pave).

## 5. 파일

- 스크립트: `scripts/B_sc_sector_fillet.py`, `B_wb_geometry.wbjn`, `B_wb_static.wbjn`, `B_mech_static.py`, `B_run.ps1`, `B_make_tables.py`
- 최종 실행(각 단계 새 세션, 환경 변수 `EXP10_AXIAL=20 EXP10_WALL=8 EXP10_THICK=4 EXP10_SPHERE_EXTRA=0.6 EXP10_SURF=0`):
  `powershell -File scripts\B_run.ps1 -Run p3p4_R3 -Cases fixed,relaxed -Levels R3` (R2, R4도 같은 식. R2는 성분 추출을 넣고 `p3p4_R2_comp`로 다시 풀었다)
- 형상: `geometry/sector_H30_t2_N24_R1.stp`, `.scdocx`
- 결과: `results/B_static_results.json`, `results/B_corner_refinement.csv`, `results/B_mech_log_*.txt`
- 그림:
  - `images/B_convergence.png`: 요소 크기 vs 응력
  - `images/B_{fixed,relaxed}_R{2,3,4}_fillet_unavg_mid.png`: 필렛 면 비평균 응력
  - `images/B_{fixed,relaxed}_R{2,3,4}_seqv_corner.png`: 끝면 모서리 응력
  - `images/B_mesh_fillet_end_p3p4_R{2,3,4}_R{2,3,4}.png`: 끝면 메시
  - `images/B_mesh_fillet_end_m_s0_R2R6_R6.png`: 실패한 R/6 메시 예
  - `images/B_one_end_R4_*.png`: P4b
- 메시 시험 그림은 `images/B_mesh_trials/`에 두고 올리지 않았다.
