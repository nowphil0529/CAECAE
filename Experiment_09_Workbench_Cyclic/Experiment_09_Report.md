# Experiment 09: Workbench 순환 대칭 조각 모델 (1/24, 모달)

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

## 4. 문제와 해결
| 문제 | 해결 |
|---|---|
| SpaceClaim 라이선스 오류 ("Cannot find license file", `a_spaceclaim_dirmod`) | 사용자 이름이 한글이라 `%TEMP%` 경로의 임시 라이선스 파일을 FlexNet이 못 읽음. 실행하는 창에서 `TEMP`/`TMP`를 `C:\cfdwork\tmp`로 바꿔 해결 |
| SpaceClaim을 Workbench 안에서 실행할 때 두께 파라미터 전달 | 별도 프로세스라 환경변수가 안 넘어감 → `logs\sc_params.txt` 파일로 전달 |
| 조각에서 벽 끝면 대신 핀 끝면이 골라질 위험 | 면 중심 반지름으로 선택 |
| 촘촘한 메시가 학생판 한도 초과 (조각 2벌) | 촘촘한 단계를 길이 40칸으로 조정, 길이 80칸은 별도 단계로 확인. 이때 Mechanical은 오류 창 없이 계속 "Solving"으로 기다려서 프로세스를 직접 종료함 |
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
| `geometry/sector_H30_t{1,2,3}_N24.stp`, `.scdocx` | 조각 형상 |
| `results/sector_modes_H30_t{1,2,3}_N24.csv` | 기본 메시, 조화 지수별 진동수 (harmonic_index, mode, freq_Hz). `_coarse`, `_fine`, `_axial80`은 수렴 단계별 목록 |
| `results/mesh_convergence.csv`, `results/comparison.csv`, `results/modes_vs_mapdl.csv` | 리포트 표 |
| `results/mechanical_results.json` | 단계별 절점·요소 수, 최저 모드, 질량, 전체 모드 |
| `results/mech_log_*.txt` | Mechanical 스크립트 로그 (면 선택, 사용 API, 메시, 솔버 경고) |
| `images/` | 리포트 그림 9장 (아래) |

| 그림 | 내용 |
|---|---|
| `wb_sector_geometry.png` | 조각 형상 iso |
| `wb_cyclic_region.png` | Cyclic Region: 왼쪽 High(+7.5°, 빨강), 오른쪽 Low(−7.5°, 파랑). 두 면이 반대쪽을 향해서 두 시점을 나란히 붙임 |
| `wb_sector_fixed_support.png` | 벽 끝면만 고정 |
| `wb_sector_mesh.png`, `wb_sector_mesh_front.png` | 조각 메시 iso, 정면 확대(핀 두께 2칸, 벽 2칸) |
| `wb_sector_mode_lowest.png`, `wb_sector_mode_lowest_front.png` | 최저 모드 1776.4 Hz (HI 5), 24개 조각으로 확장 |
| `wb_cad_360.png` | 실험 06 360° 형상 |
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
```
