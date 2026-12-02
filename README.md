# 모터 하우징 방열핀 열해석·모달 해석 (ANSYS)

모터·액추에이터용 알루미늄 하우징에 붙는 **방열핀의 높이 H, 두께 t, 개수 N**이 하우징 온도, 고유진동수, 무게에 어떤 영향을 주는지 ANSYS로 분석하고 설계를 고른 대학 CAE 프로젝트입니다.

- 해석 도구: ANSYS Student 2026 R1 (Mechanical APDL, Workbench Mechanical, Fluent)
- 자동화: Python 3.11 (PyFluent, PyMAPDL), Workbench 저널(.wbjn), SpaceClaim 스크립트
- 모든 해석을 GUI 클릭이 아니라 **스크립트로 실행**했기 때문에, 같은 스크립트를 돌리면 같은 결과를 다시 만들 수 있습니다.
- 스크립트 작성과 실행에는 AI 코딩 도우미(Claude Code)를 활용했습니다. 해석 조건과 판단 기준은 제안서와 논문을 따랐고, 모든 결과는 이론값이나 논문 실험값과 비교해 확인했습니다.

최종 보고서(61쪽): [report/final_report.pdf](report/final_report.pdf)

---

## 문제

| 항목 | 값 |
|---|---|
| 하우징 | Al6061-T6, 외경 80 mm, 길이 100 mm, 벽 두께 4 mm, 축 수평 설치 |
| 핀 설계변수 | H = 10/20/30 mm, t = 1/2/3 mm, N = 8/16/24개 (축방향 판형 핀) |
| 열 조건 | 모터 손실 40 W, 주위 25 °C 정지 공기 (자연대류) |
| 진동 조건 | 6000 rpm, 극쌍 4 → 전자기 가진 800 Hz |
| 판정 기준 | 하우징 최고 온도 ≤ 80 °C, 베어링 시트 ≤ 66 °C, 핀 고유진동수 ≥ 1040 Hz (800 Hz × 1.3) |

## 결론

| 설계 | 최고 온도 | 핀 1차 고유진동수 | 무게 |
|---|---|---|---|
| 기준안 H20·t2·N16 | 99.6 °C ❌ | 3840 Hz | 431 g |
| **추천안 H30·t2·N24** | **74.9 °C** ✅ | **1775 Hz** ✅ | **647 g** |

1. 온도에 미치는 영향은 **핀 높이 > 핀 개수 ≫ 핀 두께** 순이다. 두께는 온도를 거의 바꾸지 않지만(1~3 mm에서 1~2 K) 고유진동수를 결정한다(∝ t/H²).
2. 80 °C와 1040 Hz를 함께 만족하는 가장 가벼운 설계는 **H30·t2·N24**다. H30·t1은 온도는 통과하지만 진동(937 Hz)에서 탈락한다.
3. 베어링 시트 66 °C는 **어떤 핀 설계로도 만족하지 못한다.** 하우징 전체 온도 차이가 1 K 이하라서 핀 형상만으로는 해결되지 않는다. 팬이나 엔드캡 쪽 열 경로가 필요하다.
4. 제안서의 대류 열전달계수 가정 h = 15 W/m²K는 CFD 결과(약 5.4 W/m²K)보다 약 3배 낙관적이었다.
5. 열응력은 대표값 약 96 MPa(안전율 약 2.9)이고, 열응력에 따른 진동수 변화는 +0.07%로 무시할 수 있다.
6. 추천안의 온도 여유는 약 5 K다. 발열이 약 45.6 W 이상이거나 주위 온도가 약 30.4 °C 이상이면 80 °C를 넘는다(보간 추정).

## 실험 흐름

검증 단계(01~02)에서 해석 방법을 확인한 뒤, 같은 방법으로 설계 연구(03~08)를 진행했습니다. 09에서는 MAPDL로 했던 구조·모달 해석을 Workbench로 모두 다시 풀어 결과가 같은지 확인했습니다.

```
[검증]  01 단일 핀 열해석 ── MAPDL 결과를 1D 핀 이론과 비교 (0.004% 일치)
         └ 01_Workbench ─── 같은 문제를 Workbench로 풀어 경로 확인 (10⁻⁶ K 일치)
        02 논문 재현 ─────── Kim et al. (2013) 자연대류 실험을 Fluent 3D로 재현
                            (최적 핀 수 N=36 재현, 열량은 9~25% 보수적)
[설계]  03 기준 하우징 ───── H20·t2·N16 → 107 °C (복사 없음), 95~100 °C (복사 포함)
        04 설계 비교 ─────── 11개 설계 Fluent → 80 °C는 H30·t2·N24만 통과
        05 모달 해석 ─────── 27개 설계 MAPDL 순환 대칭 → H30·t1만 1040 Hz 탈락
        06 Workbench 모달 ── 추천안 360° 전체 모델로 교차 확인 (0.2% 일치)
        07 열응력 ────────── 추천안 열응력·열변형, 예응력 모달
        08 민감도 ────────── 두께 추정값 해소, 발열·주위 온도 민감도
[재확인] 09 Workbench 순환 대칭 ─ 27개 설계 모달 + 추천안 열응력을 Workbench로 재해석
                            (모달 MAPDL 대비 0.15~0.74%, 벽 중앙 응력 +0.1%, 원통 이론 0.000%)
```

| 폴더 | 내용 | 도구 |
|---|---|---|
| [Experiment_01](Experiment_01/) | 단일 핀 정상상태 열해석, 메시 수렴, 1D 이론 비교 | MAPDL 배치 |
| [Experiment_01_Workbench](Experiment_01_Workbench/) | 같은 핀을 SpaceClaim → Mechanical로 | Workbench |
| [Experiment_02_Kim2013](Experiment_02_Kim2013/) | 핀 달린 수평 원통 자연대류 실험(논문) 재현 | Fluent (PyFluent) |
| [Experiment_02b_Radiation](Experiment_02b_Radiation/) | 02에 표면 복사(방사율 0.1)만 추가해 다시 비교 (H20, ΔT≈32 K, N 9~72) — **일시 중단** (N 18·36·72 완료, N 9 중단, N 12 미실행), 진행표는 폴더 README | Fluent (PyFluent) |
| [Experiment_03_Baseline_Housing](Experiment_03_Baseline_Housing/) | 기준 하우징 온도, 복사 영향, h 가정 검토 | Fluent |
| [Experiment_04_Design_Study](Experiment_04_Design_Study/) | H·t·N 11개 설계 온도 비교 | Fluent |
| [Experiment_05_Modal](Experiment_05_Modal/) | 27개 설계 모달, 예응력 모달, 최종 설계 선정 | MAPDL 배치 |
| [Experiment_06_Workbench_Modal](Experiment_06_Workbench_Modal/) | 추천안 360° 모달 교차 확인 | Workbench |
| [Experiment_07_Thermal_Stress](Experiment_07_Thermal_Stress/) | 추천안 열응력·열변형, Static → Pre-stressed Modal | MAPDL + Workbench |
| [Experiment_08_Sensitivity](Experiment_08_Sensitivity/) | 두께 보완 계산, 발열 50 W·주위 40 °C 민감도 | Fluent |
| [Experiment_09_Workbench_Cyclic](Experiment_09_Workbench_Cyclic/) | 순환 대칭 조각 모델로 27개 설계 모달, 메시 수렴(모든 방향 균일 세분화, 육면체·사면체 비교), 메시 품질(skewness 등), 추천안 열응력 메시 연구, 핀 없는 원통 이론 검증 | Workbench |

각 폴더의 `Experiment_0X_Report.md`에 목적, 조건, 결과, 검증, 한계가 정리돼 있습니다.

## 문서

| 문서 | 내용 |
|---|---|
| [docs/01_reasoning.md](docs/01_reasoning.md) | **왜 이렇게 했는지**: 단계별 판단 근거, 논문 선택, 가정과 원칙 |
| [docs/02_how_to_run.md](docs/02_how_to_run.md) | **따라 하기**: 설치, 환경 설정, 실험별 실행 순서와 명령 |
| [docs/03_troubleshooting.md](docs/03_troubleshooting.md) | 실제로 겪은 ANSYS 오류와 해결법 |
| [docs/04_symmetry_mesh.md](docs/04_symmetry_mesh.md) | 대칭 단순화와 메시 설계 근거 |

## 폴더 구조

```
Experiment_0X_*/
  Experiment_0X_Report.md   보고서
  scripts/                  실행 스크립트 (Python, PowerShell, .wbjn, SpaceClaim)
  apdl/                     MAPDL 입력 파일
  geometry/                 STEP / SpaceClaim 형상
  results/                  결과 CSV, JSON
  images/                   그래프, ANSYS 화면
  logs/                     실행하면 로그가 여기에 생김 (저장소에는 비어 있음)
docs/                       설명 문서
report/final_report.pdf     최종 보고서
report_draft/               MSDE327 제출용 리포트 초안 (생성 스크립트, 한글 초안 .docx, 영어 틀 .docx)
Report_Figures/             리포트 그림 (그래프 생성 스크립트, Fluent·Workbench 캡처)
requirements.txt            Python 패키지
```

ANSYS 결과 파일(.rst, .rth, .cas.h5, .mechdb 등, 원본 기준 약 530 MB)과 Workbench 프로젝트는 저장소에 넣지 않았습니다. 스크립트를 실행하면 다시 만들어집니다.

## 참고 문헌

1. H. J. Kim, B. H. An, J. Park, D.-K. Kim, "Experimental study on natural convection heat transfer from horizontal cylinders with longitudinal plate fins," *Journal of Mechanical Science and Technology* 27(2), 593–599 (2013). doi:[10.1007/s12206-012-1236-3](https://doi.org/10.1007/s12206-012-1236-3) — 실험 02의 검증 기준
2. M. Grabowski et al., "Numerical simulation and experimental verification of heat transfer from a finned housing of an electric motor," *Energy Conversion and Management* 125, 91–96 (2016). doi:[10.1016/j.enconman.2016.05.038](https://doi.org/10.1016/j.enconman.2016.05.038) — 방법론 참고

논문 PDF는 저작권 때문에 포함하지 않았습니다. 실험 02에서 사용한 논문 Table 2 수치만 [Experiment_02_Kim2013/paper_data](Experiment_02_Kim2013/paper_data/)에 옮겨 적었습니다.
