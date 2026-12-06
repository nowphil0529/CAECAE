# Experiment 09: Workbench 순환 대칭 조각 모델 (1/N; 모달 27개 설계, 정적 열응력)

## 1. 목적
실험 05의 순환 대칭(1/24 조각) 모달은 MAPDL 명령어로만 있어 ANSYS 화면 그림이 없었다. 같은 조각 모델을 **Workbench Mechanical의 Cyclic Region**으로 다시 만들어 대칭 설정, 메시, 메시 수렴, 결과를 Workbench 화면과 숫자로 확보한다.

## 2. 모델
| 항목 | 값 |
|---|---|
| 형상 | SpaceClaim 스크립트(`sc_sector_geometry.py`). 15° 부채꼴(θ = −7.5° ~ +7.5°), 하우징 r 36~40 mm, 길이 100 mm, 핀 1개를 θ = 0°에(r 38 → 70 mm, 두께 t, 벽과 합침). 양끝면에 핀 뿌리 호(r = 40 mm)를 새겨 벽 끝면과 핀 끝면을 나눔 |
| 부피 확인 | t2 조각 9.980×10⁻⁶ m³ → ×24×2700 kg/m³ = **646.72 g** (실험 05: 646.66 g) |
| 재료 | Al6061-T6: E 68.9 GPa, ν 0.33, ρ 2700 kg/m³ |
| 대칭 | Symmetry → **Cyclic Region**. Low = θ −7.5° 옆면, High = θ +7.5° 옆면, 원통 좌표계(원점, z축). Low/High 면 메시는 Mechanical이 절점 대응표(`_CYCLICMAP`)로 맞춤 → Match Control 불필요 (`images/wb_cyclic_region.png`) |
| 경계조건 | **벽 끝면(z = 0, 100 mm)만 고정**, 핀 끝면 자유. 조각에서는 핀 끝면(60 mm²)이 벽 끝면(40 mm²)보다 커서 "가장 큰 면" 대신 **면 중심 반지름 < 40 mm**로 벽 끝면을 고름 (`images/wb_sector_fixed_support.png`) |
| 해석 | Modal, 예응력 없음, 조화 지수 0~12 전부, 조화 지수마다 6개 모드 (실험 05와 같음) |
| 기본 메시 | 2차 육면체(SOLID186, MultiZone), 단면 1.25 mm, 핀 두께 2칸, 벽 두께 2칸, 길이 40칸 → **16,005 절점, 2,800 요소** (실험 05 MAPDL: 16,372 절점) (`images/wb_sector_mesh.png`, `wb_sector_mesh_front.png`) |

사용한 Mechanical API: `Model.AddSymmetry().AddCyclicRegion()` → `LowBoundaryLocation`, `HighBoundaryLocation`, `CoordinateSystem`; `AnalysisSettings.HarmonicIndexRange = CyclicHarmonicIndex.Manual`, `MinimumHarmonicIndex = 0`, `MaximumHarmonicIndex = 12`, `HarmonicIndexInterval = 1`, `MaximumModesToFind = 6`; 결과 `TotalDeformation.HarmonicIndex`, `CyclicMode`; 360° 표시 `Solution.NumberofSectors = 24`. 전체 진동수 목록은 Solution에 넣은 APDL 명령 조각(`SET,조화지수+1,모드` → CSV)으로 뽑았고, 가장 낮은 모드는 Mechanical 결과 객체 값과 같음을 확인했다(1776.406 Hz).

## 3. 결과

### 3.1 조각 vs MAPDL vs 360°
| 설계 | Workbench 조각 [Hz] | MAPDL 조각 (실험 05) [Hz] | 차이 | Workbench 360° (실험 06) [Hz] | 질량 360° 환산 [g] (실험 05) |
|---|---|---|---|---|---|
| H30·t1·N24 | 934.5 (HI 5) | 936.4 | −0.20 % | — | 452.27 (452.26) |
| **H30·t2·N24** | **1776.4 (HI 5)** | 1773.7 | **+0.15 %** | 1777.3 (−0.05 %) | 646.72 (646.66) |
| H30·t3·N24 | 2474.8 (HI 5) | 2474.4 | +0.02 % | — | 841.25 (841.06) |

- 합격 기준(MAPDL과 약 0.5 % 이내)을 세 설계 모두 만족한다. 조화 지수 0~12의 **모든 모드 78개**를 MAPDL과 짝지어도 t1 −0.20~−0.10 %, t2 +0.03~+0.16 %, t3 −0.02~+0.06 %다 (`results/modes_vs_mapdl.csv`).
- 가장 낮은 모드는 세 설계 모두 조화 지수 5(이웃 핀끼리 위상이 75°씩 어긋나며 휘는 모드)이고, 모드 순서(HI 5, 6, 4, 7, 8 …)도 실험 05와 같다. 360°로 확장한 모양: `images/wb_sector_mode_lowest.png`.
- 질량은 `solve.out`의 TOTAL MASS(조각 2벌, NMM 단위)에서 환산했다.
- 설계 선정 근거를 Workbench 숫자로 다시 확인했다: t1은 934.5 Hz로 기준 1040 Hz 미만(탈락), t3는 2474.8 Hz로 충분하지만 841 g(t2보다 +30 %)으로 무겁다. **t2: 1776.4 Hz, 646.7 g**.

### 3.2 메시 수렴 (H30·t2·N24)
| 단계 | 단면 [mm] | 길이 칸 | 핀 두께 칸 | 절점 | 요소 | 최저 진동수 [Hz] | 변화 |
|---|---|---|---|---|---|---|---|
| 성긴 | 2.5 | 20 | 2 | 4,497 | 760 | 1785.4 | — |
| **기본** | 1.25 | 40 | 2 | 16,005 | 2,800 | **1776.4** | −0.50 % |
| 촘촘한 | 0.625 | 40* | 4 | 53,201 | 10,880 | 1766.4 | −0.57 % |
| 길이 확인 | 1.25 | 80 | 2 | 30,837 | 5,440 | 1776.4 | 0.00 % (기본 대비) |

\* 계획은 길이 80칸(105,441 절점)이었으나 학생판이 거부했다. 순환 대칭 솔버는 조각을 한 벌 더 만들기 때문에 조각 메시가 **64,000 절점**(128,000의 절반)을 넘으면 계산하지 않는다. 그래서 촘촘한 단계는 길이 40칸으로 두고, 길이 방향 영향은 "길이 확인" 단계(80칸)로 따로 봤다.

- 길이 방향: 40 → 80칸에서 변화 0.00 % → 기본 40칸으로 충분하다.
- 단면: 2.5 → 1.25 → 0.625 mm에서 −0.50 %, −0.57 %로 **변화량이 줄지 않았다.** 단조 감소이지만 깔끔한 수렴은 아니다. 실험 05 MAPDL에서도 1.6만 → 5.3만 절점에서 0.6 % 차이가 났으므로 같은 경향이다. 원인은 확인하지 않았다(후보: 핀 뿌리의 직각 모서리, 고정된 벽 끝면과 자유 핀 끝면이 만나는 모서리).
- 크기로는 0.5 % 수준이어서 설계 판단(1040 Hz 기준 대비 여유 약 70 %, 가진 800 Hz)에는 영향이 없다. 가장 촘촘한 값을 써도 1766 Hz다.
- 메시 품질(`results/mesh_quality_H30_t2_N24.csv`): 요소 품질 평균 0.37 / **0.63** / 0.25, 종횡비 평균 4.9 / **2.6** / 5.1, skewness 최대 0.16 / 0.16 / 0.16(기준 0.95). 길이 방향 요소(약 2.5 mm)와 단면 크기가 비슷한 1.25 mm가 요소 모양이 가장 좋다. 성긴 단계는 두께 방향이, 촘촘한 단계는 길이 방향이 길쭉하다. → 기본 메시를 1.25 mm로 둔 근거 (`images/mesh_quality_compare.png`, `scripts/plot_mesh_quality_compare.py`)

![메시 단계별 품질 비교](images/mesh_quality_compare.png)

### 3.3 27개 설계 (P7)
같은 방법으로 H 10·20·30 mm × t 1·2·3 mm × N 8·16·24 전부를 계산했다. 조각은 360°/N(N8 = 45°, N16 = 22.5°, N24 = 15°), 조화 지수 0 ~ N/2, 조화 지수마다 6개 모드, 메시는 P2 기본 규칙(2차 육면체, 단면 1.25 mm, 핀 두께 2칸, 벽 2칸, 길이 40칸), 벽 끝면만 고정, 예응력 없음. H30·N24 세 설계도 같은 스크립트로 다시 계산했고 3.1과 같은 값이 나왔다.

**모드 구분:** 모드마다 (핀 끝 절점 최대 |U|) / (벽 절점 최대 |U|)를 Solution 안의 APDL 명령 조각으로 계산했다. 핀 끝 = r > 40 + 0.9H mm 절점, 벽 = r ≤ 40 mm 절점(조각 + 솔버가 만든 복제 조각, `CSYS,1`, `NSORT,U,SUM`). 비가 3 이상이면 핀 모드, 아니면 몸통 모드(실험 05와 같은 3.0 기준). 이 구분은 27개 설계의 모든 조화 지수에서 실험 05 MAPDL의 구분과 같았다(`results/all27_hi_vs_mapdl.csv`).

| 설계 | 절점 | 가장 낮은 핀 모드 [Hz] (HI) | MAPDL 핀 모드 [Hz] | 차이 | 가장 낮은 모드 [Hz] (종류) | MAPDL 가장 낮은 모드 [Hz] | 질량 [g] |
|---|---|---|---|---|---|---|---|
| H30·t1·N8 | 23,173 | 934.2 (4) | 936.4 | −0.24 % | 934.2 (핀) | 936.4 | 322.66 |
| H30·t1·N16 | 17,797 | 935.0 (5) | 936.8 | −0.19 % | 935.0 (핀) | 936.8 | 387.46 |
| H30·t1·N24 | 16,005 | 934.5 (5) | 936.4 | −0.20 % | 934.5 (핀) | 936.4 | 452.27 |
| H30·t2·N8 | 22,725 | 1765.7 (4) | 1760.8 | +0.28 % | 1765.7 (핀) | 1760.8 | 387.48 |
| H30·t2·N16 | 17,349 | 1778.3 (5) | 1774.1 | +0.24 % | 1778.3 (핀) | 1774.1 | 517.10 |
| **H30·t2·N24** | 16,005 | **1776.4 (5)** | 1773.7 | +0.15 % | 1776.4 (핀) | 1773.7 | **646.72** |
| H30·t3·N8 | 22,277 | 2413.2 (4) | 2404.8 | +0.35 % | 2413.2 (핀) | 2404.8 | 452.32 |
| H30·t3·N16 | 16,901 | 2471.9 (5) | 2460.5 | +0.46 % | 2471.9 (핀) | 2460.5 | 646.78 |
| H30·t3·N24 | 15,109 | 2474.8 (5) | 2474.4 | +0.02 % | 2474.8 (핀) | 2474.4 | 841.25 |
| H20·t1·N8 | 19,589 | 2080.9 (4) | 2088.0 | −0.34 % | 2080.9 (핀) | 2088.0 | 301.06 |
| H20·t1·N16 | 14,213 | 2082.6 (4) | 2088.4 | −0.28 % | 2082.6 (핀) | 2088.4 | 344.26 |
| H20·t1·N24 | 12,421 | 2080.6 (4) | 2086.6 | −0.29 % | 2080.6 (핀) | 2086.6 | 387.47 |
| H20·t2·N8 | 19,589 | 3819.1 (4) | 3804.9 | +0.37 % | 3819.1 (핀) | 3804.9 | 344.28 |
| H20·t2·N16 | 13,765 | 3852.0 (4) | 3840.5 | +0.30 % | 3852.0 (핀) | 3840.5 | 430.70 |
| H20·t2·N24 | 12,421 | 3836.2 (5) | 3828.9 | +0.19 % | 3836.2 (핀) | 3828.9 | 517.12 |
| H20·t3·N8 | 18,693 | 4974.8 (4) | 4940.3 | **+0.70 %** | 4974.8 (핀) | 4940.3 | 387.52 |
| H20·t3·N16 | 13,317 | 5118.7 (4) | 5094.1 | +0.48 % | 5118.7 (핀) | 5094.1 | 517.18 |
| H20·t3·N24 | 11,525 | 5057.8 (0) | 5054.3 | +0.07 % | 5057.8 (핀) | 5054.3 | 646.85 |
| H10·t1·N8 | 16,005 | 7973.0 (4) | 7991 | −0.23 % | 7214.2 (몸통, HI 2) | 7210.9 | 279.46 |
| H10·t1·N16 | 10,629 | 7906.3 (1) | 7933.3 | −0.34 % | 7211.1 (몸통, HI 2) | 7208.0 | 301.06 |
| H10·t1·N24 | 9,285 | 7809.6 (1) | 7847.1 | −0.48 % | 7193.1 (몸통, HI 2) | 7190.8 | 322.67 |
| H10·t2·N8 | 15,557 | 12081.7 (0) | 12053 | +0.24 % | 7199.3 (몸통, HI 2) | 7194.0 | 301.08 |
| H10·t2·N16 | 10,181 | 11240.4 (0) | 11213 | +0.24 % | 7174.3 (몸통, HI 2) | 7166.7 | 344.30 |
| H10·t2·N24 | 8,837 | 11847.5 (5) | 11829 | +0.16 % | 7119.6 (몸통, HI 2) | 7114.2 | 387.52 |
| H10·t3·N8 | 15,109 | 16555.0 (2) | 16472 | **+0.50 %** | 7171.8 (몸통, HI 2) | 7158.0 | 322.72 |
| H10·t3·N16 | 9,733 | 15125.7 (6) | 15015 | **+0.74 %** | 7118.3 (몸통, HI 2) | 7099.0 | 387.58 |
| H10·t3·N24 | 7,941 | 14279.8 (6) | 14238 | +0.29 % | 7029.4 (몸통, HI 2) | 7007.9 | 452.45 |

(`results/all27_summary.csv`, 설계별 전체 모드 `results/sector_modes_<설계>.csv`)

- **핀 모드:** MAPDL과 −0.48 ~ +0.74 %. 27개 중 24개가 0.5 % 이내, 3개(H20·t3·N8 +0.70 %, H10·t3·N8 +0.50 %, H10·t3·N16 +0.74 %)가 조금 넘는다. 가장 낮은 핀 모드의 조화 지수는 27개 모두 실험 05와 같다.
- **가장 낮은 모드:** H30·H20 18개는 핀 모드, H10 9개는 몸통 모드(HI 2, 약 7000~7200 Hz)로 실험 05와 같다. 몸통 모드는 MAPDL과 +0.03 ~ +0.31 %.
- **질량:** 27개 모두 MAPDL보다 0 ~ 0.19 g 무겁다(최대 H30·t3·N24 841.25 vs 841.06 g, 0.02 %).
- **설계 판단은 바뀌지 않는다:** 1040 Hz 기준 미만은 H30·t1(N8·16·24, 934~935 Hz)뿐이고, 800 Hz 가진에 가까운 모드도 이 세 설계뿐이다(실험 05와 같은 결론).

**0.5 %를 넘은 3개 설계 (조건은 바꾸지 않음).** 조화 지수별 가장 낮은 진동수를 MAPDL과 짝지으면(`results/all27_hi_vs_mapdl.csv`), H20·t3·N8은 HI 0~4 전부 +0.70 ~ +0.82 %로 **거의 일정한 차이**다. 순환 대칭 결합(조각 경계)에 문제가 있으면 조화 지수에 따라 차이가 달라져야 하므로, 원인은 결합이 아니라 **핀 단면 메시**로 본다. 두 모델은 같은 규칙(1.25 mm, 핀 두께 2칸, 길이 40칸)이지만 MAPDL은 단면 2D 사각형 메시를 길이 방향으로 밀어낸 것이고 Workbench는 MultiZone이 단면을 따로 나눈다. 차이의 방향도 핀 두께에 따라 정해진다: 핀 모드는 t1에서 Workbench가 낮고(−0.19 ~ −0.48 %), t2·t3에서 높다(+0.02 ~ +0.74 %). 3.2의 메시 수렴에서 기본 → 촘촘한 메시 변화가 −0.57 %였으므로, 이 크기의 메시에서는 두 프로그램 모두 0.5 % 수준의 이산화 오차를 가진다. 촘촘한 메시로 이 3개를 다시 계산해 확인하지는 않았다(N8 조각은 촘촘한 메시에서 학생판 한도 6.4만 절점에 가까움).

**한계(3.3):** 조화 지수마다 6개 모드만 구하므로(실험 05와 같음) H10처럼 핀 모드가 몸통 모드보다 훨씬 높은 설계에서는 "가장 낮은 핀 모드"가 구한 범위 안에서의 값이다. 실험 05와 같은 범위이므로 비교에는 영향이 없다.

### 3.4 정적 구조해석 (열응력, P8)
같은 15° 조각과 Cyclic Region으로 **Static Structural**을 풀었다(균일 온도라 하중도 순환 대칭). 재료에 열팽창계수 α = 23.6×10⁻⁶ /K(Secant)를 넣고, Thermal Condition 74.86 °C를 몸체 전체에, 기준 온도(Environment Temperature) 25 °C. 값은 Solution의 APDL 명령 조각으로 뽑고(단위 mm·MPa, `results/static_results.json`), 최대 응력은 Mechanical 결과 객체 값과 같음을 확인했다. 스크립트: `wb_static_exp09.wbjn`, `mech_static_exp09.py`, `run_p8.ps1`, 표 `make_static.py`.

**P8-1. H30·t2·N24, 벽 끝면 전체 고정(실험 07 A 조건), 핀 끝면 자유** (`results/static_mesh_study.csv`)

| 단계 | 단면 [mm] | 길이 칸 | 핀 두께 칸 | 절점 | 요소 | 벽 중앙 von Mises 최대 [MPa] | 핀 중앙 최대 [MPa] r > 40 / r ≥ 41 | 전체 최대 = 끝 모서리 [MPa] | 안쪽 면 반경 변위 [μm] | 핀 끝 축방향 변위 [μm] |
|---|---|---|---|---|---|---|---|---|---|---|
| 성긴 | 2.5 | 20 | 2 | 4,497 | 760 | 95.97 | 72.76 / 72.76 | 243.5 | 65.57 | 77.71 |
| **기본** | 1.25 | 40 | 2 | 16,005 | 2,800 | **95.74** | **77.40** / 77.40 | 301.5 | **65.57** | **77.69** |
| 촘촘한 | 0.625 | 40 | 4 | 53,201 | 10,880 | 95.61 | 79.56 / 76.61 | 344.1 | 65.54 | 77.65 |
| MAPDL 실험 07 A (1.25 → 0.625 mm) | | | | 16,372 → 46,071 | | 95.7 → 95.3 | 77.4 (r ≥ 41) | 343 → 375 | 65.6 | 77.6 |
| Workbench 360° (실험 07) | | | | | | 95.3 | | 273 | | |

- **벽 중앙은 수렴한다:** 95.97 → 95.74 → 95.61 MPa(−0.24 %, −0.14 %). MAPDL과 기본 메시끼리 +0.1 %(95.74 vs 95.65), 촘촘한 메시끼리 +0.3 %(95.61 vs 95.35).
- **변위도 수렴한다:** 안쪽 면 반경 변위 65.57 → 65.57 → 65.54 μm, 핀 끝 축방향 77.71 → 77.69 → 77.65 μm. MAPDL(65.6, 77.6 μm)과 약 0.1 % 차이.
- **핀 중앙:** 기본 메시 77.40 MPa로 MAPDL 77.4 MPa와 같다. TASK의 정의(r > 40 mm)로 고르면 촘촘한 메시에서 핀 뿌리에 더 가까운 절점이 들어와 79.56 MPa가 되고, 실험 07 정의(r ≥ 41 mm)로는 76.61 MPa다(−1.0 %).
- **끝 모서리는 수렴하지 않는다(응력 특이점):** 전체 최대는 세 단계 모두 고정된 벽 끝면 바깥 모서리(r = 40.0 mm, z = 100 mm)이고, 243.5 → 301.5 → 344.1 MPa로 메시를 줄일 때마다 커졌다(+24 %, +14 %). 실험 07 MAPDL(343 → 375 MPa)과 같은 거동이다. 정확한 위치는 핀 뿌리 바로 옆 벽 모서리(핀 폭 |y| ≤ 1 mm 바로 바깥, y = −3.2 / −2.0 / −1.6 mm로 메시를 줄일수록 핀 뿌리 쪽으로 다가감)이고, 핀 폭 안쪽 호(새긴 핀 뿌리 호)만 보면 186.9 → 202.9 → 279.0 MPa다. 대표 응력은 실험 07과 같이 수렴하는 벽 중앙 값(약 96 MPa)을 쓴다.
- 그림: `images/wb_static_sector_seqv.png`(기본 메시, 24개 조각으로 확장), `images/wb_static_corner_zoom.png`(최대 위치 확대). 이번 그림부터 `ExtAPI.Graphics.GlobalLegendSettings.ShowDateAndTime = False`로 날짜 줄을 껐다.

**P8-2. 설정 검증: 핀 없는 원통 (실험 07 C 조건)** (`results/static_tube_check.csv`)
- 형상: 벽만(r 36~40 mm, 길이 100 mm) 15° 조각(`sc_sector_geometry.py`에 H = 0 → `sector_tube_N24`, 부피 3.979351×10⁻⁶ m³ = 이론값), Cyclic Region, 기본 메시(4,357 절점, 720 요소).
- 하중 74.86 °C / 기준 25 °C. 구속: 양끝면에 Displacement(원통 좌표계) — 원주(Y)·축(Z) 0, 반경(X) 자유.
- 이론: σz = −EαΔT = −81.074 MPa, σr = σθ = 0, 안쪽 면 반경 변위 (1 + ν)αΔT·r = 56.340 μm.

| 값 | Workbench | 이론 | 차이 |
|---|---|---|---|
| 축방향 응력 σz (최소 / 최대, 조각 전체) | −81.0744 / −81.0743 MPa | −81.0744 MPa | 0.000 % |
| 반경 응력 σr 최대 크기 | 1.9×10⁻⁵ MPa | 0 | — |
| 원주 응력 σθ 최대 크기 | 2.7×10⁻⁵ MPa | 0 | — |
| von Mises 최대 | 81.0744 MPa | 81.074 MPa | 0.000 % |
| 안쪽 면 반경 변위 (z = 50 mm) | 56.340 μm | 56.340 μm | 0.000 % |

- 응력이 조각 전체에서 균일하고(최소·최대 차이 0.0001 MPa) 이론과 같다. 바깥 면 반경 변위 62.600 μm도 (1 + ν)αΔT·40 mm = 62.600 μm와 같다. → 재료(α Secant, 기준 온도), Thermal Condition, Cyclic Region, 원통 좌표계 변위 조건이 모두 맞게 들어갔다.
- 그림: `images/wb_static_tube_sz.png` (축방향 응력, 범례 −81.074 MPa 한 값).

## 4. 문제와 해결
| 문제 | 해결 |
|---|---|
| SpaceClaim 라이선스 오류 ("Cannot find license file", `a_spaceclaim_dirmod`) | 사용자 이름이 한글이라 `%TEMP%` 경로의 임시 라이선스 파일을 FlexNet이 못 읽음. 실행하는 창에서 `TEMP`/`TMP`를 `C:\cfdwork\tmp`로 바꿔 해결 |
| SpaceClaim을 Workbench 안에서 실행할 때 두께 파라미터 전달 | 별도 프로세스라 환경변수가 안 넘어감 → `logs\sc_params.txt` 파일로 전달 |
| 조각에서 벽 끝면 대신 핀 끝면이 골라질 위험 | 면 중심 반지름으로 선택 |
| 촘촘한 메시가 학생판 한도 초과 (조각 2벌) | 촘촘한 단계를 길이 40칸으로 조정, 길이 80칸은 별도 단계로 확인. 이때 Mechanical은 오류 창 없이 계속 "Solving"으로 기다려서 프로세스를 직접 종료함 |
| P7: 원래 노트북의 커밋과 푸시가 겹침 | 푸시가 거절되면 `git fetch` → `git merge origin/main`(실험 09 파일과 겹치지 않음) → 다시 푸시 |
| P8: 원통 형상을 만들 때 SpaceClaim이 11초 만에 꺼지고 STEP 파일이 안 생김(스크립트 로그 없음) | 같은 명령을 다시 실행하니 정상. 원인은 확인하지 못함. `run_p8.ps1`은 STEP 파일이 없으면 다시 만들므로 그대로 재실행하면 된다 |
| P8: 그림 위 날짜 "오후"가 □□로 깨짐 | `ExtAPI.Graphics.GlobalLegendSettings.ShowDateAndTime = False` |
| P7: 핀 모드·몸통 모드 구분 | Solution의 APDL 명령 조각에 핀 끝/벽 최대 변위 비를 추가(3.3) |
| `CoordinateSystemType` 형식 오류 | `CoordinateSystemTypeEnum.Cylindrical` 사용 |
| Mechanical 메시지 `Invalid "Geometry"` (Error), "hard sizing on low surface edges may not be held" (Info) | 매 실행 남지만 메시 생성·계산·결과는 정상(RUN COMPLETED, 절점 대응표 생성, MAPDL과 일치). 원인은 확인하지 못함. 벽 두께 방향 분할은 Low·High 두 면의 모서리에 모두 걸어 둠 |

## 5. 파일
| 파일 | 내용 |
|---|---|
| `summary.html` | 결과 정리 페이지 (브라우저로 열기, `images/` 그림 사용) |
| `scripts/sc_sector_geometry.py` | SpaceClaim 조각 형상 (H, t 파라미터, 끝면 핀 뿌리 호 새기기) |
| `scripts/wb_geometry_exp09.wbjn` | Workbench에서 SpaceClaim을 열어 t1·t2·t3 조각 생성 |
| `scripts/wb_exp09.wbjn`, `scripts/mech_exp09.py` | 재료 → 원통 좌표계 → Cyclic Region → 메시 → 고정 → 모달(HI 0~12, 6모드) → 결과·그림 |
| `scripts/wb_images_exp09.wbjn`, `scripts/mech_images_exp09.py` | 계산된 프로젝트를 다시 열어 360° 확장 모드, Cyclic Region 양쪽 그림 |
| `scripts/capture_window.ps1`, `scripts/join_cyclic.ps1` | Mechanical 창 전체 캡처, Cyclic Region 두 시점 합치기 |
| `scripts/wb_cad360_image.wbjn` | 실험 06 360° 형상 그림 |
| `scripts/make_tables.py` | 표 만들기 (메시 수렴, 비교, 모드별 비교) |
| `scripts/run_p7.ps1`, `scripts/make_all27.py` | P7: H 하나(9개 설계)씩 형상 + 계산, 27개 요약표·조화 지수별 비교 |
| `geometry/sector_H{10,20,30}_t{1,2,3}_N{8,16,24}.stp`, `.scdocx` | 조각 형상 27개 |
| `results/sector_modes_<설계>.csv` | 27개 설계, 기본 메시, 조화 지수별 진동수 (harmonic_index, mode, freq_Hz, tip_wall_ratio, type). H30·N24의 `_base`, `_coarse`, `_fine`, `_axial80`은 P2·P3 단계별 목록 |
| `results/all27_summary.csv`, `results/all27_hi_vs_mapdl.csv` | P7 요약표, 조화 지수별 가장 낮은 진동수 Workbench vs MAPDL |
| `results/all27_results.json`, `results/mech_log_p7_<설계>.txt` | P7 설계별 절점·질량·전체 모드, Mechanical 로그 |
| `scripts/wb_static_exp09.wbjn`, `scripts/mech_static_exp09.py`, `scripts/run_p8.ps1`, `scripts/make_static.py` | P8 정적 열응력 (조각, 원통 검증) |
| `geometry/sector_tube_N24.stp`, `.scdocx` | P8-2 핀 없는 원통 조각 |
| `results/static_mesh_study.csv`, `results/static_tube_check.csv`, `results/static_results.json`, `results/mech_log_p8_*.txt` | P8 표, 단계별 값(APDL + Mechanical 결과 객체), 로그 |
| `images/wb_static_sector_seqv.png`, `wb_static_corner_zoom.png`, `wb_static_tube_sz.png` | P8 그림 (날짜 줄 없음) |
| `results/mesh_convergence.csv`, `results/comparison.csv`, `results/modes_vs_mapdl.csv` | 리포트 표 |
| `results/mechanical_results.json` | 단계별 절점·요소 수, 최저 모드, 질량, 전체 모드 |
| `results/mech_log_*.txt` | Mechanical 스크립트 로그 (면 선택, 사용 API, 메시, 솔버 경고) |
| `images/` | 리포트 그림 12장 (아래) |

| 그림 | 내용 |
|---|---|
| `wb_sector_geometry.png` | 조각 형상 iso |
| `wb_cyclic_region.png` | Cyclic Region: 왼쪽 High(+7.5°, 빨강), 오른쪽 Low(−7.5°, 파랑). 두 면이 반대쪽을 향해서 두 시점을 나란히 붙임 |
| `wb_sector_fixed_support.png` | 벽 끝면만 고정 |
| `wb_sector_mesh.png`, `wb_sector_mesh_front.png` | 조각 메시 iso, 정면 확대(핀 두께 2칸, 벽 2칸) |
| `wb_sector_mode_lowest.png`, `wb_sector_mode_lowest_front.png` | 최저 모드 1776.4 Hz (HI 5), 24개 조각으로 확장 |
| `wb_cad_360.png` | 실험 06 360° 형상 |
| `wb_static_sector_seqv.png`, `wb_static_corner_zoom.png`, `wb_static_tube_sz.png` | P8 열응력: von Mises 24개 조각 확장, 최대 위치 확대, 원통 축방향 응력 (날짜 줄 없음) |
| `wb_tree_screen.png` | Mechanical 전체 화면 (트리: Cyclic Region, Mesh, Modal, Solution; 세부: Low/High, 원통 좌표계). 1600×856 |

실행 방법 (이 노트북은 사용자 이름이 한글이라 TEMP 변경 필요):
```powershell
$env:TEMP = 'C:\cfdwork\tmp'; $env:TMP = 'C:\cfdwork\tmp'
$env:FIN_CAE_ROOT = 'C:\cfdwork\fin-housing-cae'
$wb = 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe'
$e = "$env:FIN_CAE_ROOT\Experiment_09_Workbench_Cyclic\scripts"
$env:EXP09_TLIST = '2,1,3'; & $wb -B -R "$e\wb_geometry_exp09.wbjn"                       # 형상
$env:EXP09_TAG = 'H30_t2_N24'; $env:EXP09_LEVELS = 'coarse,fine,axial80,base'; $env:EXP09_IMAGES = '1'
& $wb -I -X -R "$e\wb_exp09.wbjn"                                                           # t2 + 수렴 + 그림
$env:EXP09_LEVELS = 'base'; $env:EXP09_IMAGES = '0'
foreach ($t in 'H30_t1_N24', 'H30_t3_N24') { $env:EXP09_TAG = $t; & $wb -I -X -R "$e\wb_exp09.wbjn" }
& $wb -I -R "$e\wb_images_exp09.wbjn"; & "$e\capture_window.ps1"; & "$e\join_cyclic.ps1"   # 그림 (끝나면 창 닫기)
& $wb -I -X -R "$e\wb_cad360_image.wbjn"
py -3 "$e\make_tables.py"
# P7: 27개 설계 (H 하나에 약 25분, 설계당 2.5~2.8분)
foreach ($h in 30, 20, 10) { powershell -ExecutionPolicy Bypass -File "$e\run_p7.ps1" -H $h }
py -3 "$e\make_all27.py"
# P8: 정적 열응력
powershell -ExecutionPolicy Bypass -File "$e\run_p8.ps1" -Tag H30_t2_N24 -Levels coarse,fine,base
powershell -ExecutionPolicy Bypass -File "$e\run_p8.ps1" -Tag tube_N24 -Levels base
py -3 "$e\make_static.py"
```
