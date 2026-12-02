# Experiment 06: 추천 설계 H30·t2·N24 모달 해석 (Workbench 교차 검증)

## 1. 목적
실험 05는 MAPDL 명령어 파일과 순환 대칭(1/24 조각) 모델로 진동을 계산했다. 이번 실험은 추천 설계를 **Workbench Mechanical에서 360° 전체 모델로 다시 계산**한다. 형상, 메시, 해석 방법이 모두 다른 경로로 같은 결과가 나오는지 확인하고, GUI 화면에서 결과를 볼 수 있게 한다.

## 2. 모델
| 항목 | 값 |
|---|---|
| 형상 | SpaceClaim 스크립트로 만든 360° 하우징. 내경 72 mm, 외경 80 mm, 길이 100 mm, 핀 H 30 mm·t 2 mm·24개. 실험 05와 같은 방식(핀 직사각형을 벽 두께 중간부터 시작해 벽과 합침) → STEP |
| 재료 | Al6061-T6: E 68.9 GPa, ν 0.33, ρ 2700 kg/m³ |
| 메시 | 2차 육면체(MultiZone), 단면 약 2 mm, 길이 방향 20분할, 핀 두께 2분할. 절점 125,904개, 요소 22,480개 (학생판 한도 128,000 절점 이내) |
| 경계 조건 | 양끝 **벽 끝면만 고정**, 핀 끝면은 자유 (실험 05와 같음). 이를 위해 SpaceClaim에서 끝면에 핀 뿌리 경계(r = 40 mm 호)를 새겨 면을 나눴다 |
| 해석 | Modal, 예응력 없음, 모드 30개 |

## 3. 결과
솔버가 계산한 질량은 646.7 g이다. 실험 05의 646.66 g과 같다.

| 모드 | Workbench [Hz] | MAPDL 순환 대칭 (실험 05) [Hz] | 차이 |
|---|---|---|---|
| 1, 2 | 1777.3, 1777.6 | 1773.7 (HI 5 쌍) | +0.20 ~ +0.22% |
| 3 ~ 24 | 1779.7 ~ 1815.6 | 1776.4 ~ 1811.6 | +0.18 ~ +0.24% |
| 25 ~ 30 | 2176.2 ~ 2177.7 | 2172.4 ~ 2172.9 | +0.17 ~ +0.22% |

- 30개 모드가 모두 **0.17~0.24%** 안에서 일치한다. 전체 표는 `results/wb_vs_mapdl_modes.csv`에 있다.
- 1~24번은 핀 24개가 함께 휘는 첫 번째 핀 모드다. 이웃한 핀끼리 휘는 위상만 다르다(조화 지수 0~12). MAPDL에서 짝으로 나온 같은 진동수가 Workbench에서는 0.01~0.3 Hz 정도 벌어지는데, 360° 메시가 완전히 대칭이 아니어서 생기는 정상적인 현상이다.
- 진동 모양도 같다. 벽은 거의 움직이지 않고 핀만 휜다(`images/wb_mode_1.png`).
- 최저 1777 Hz는 기준 1040 Hz와 가진 800 Hz보다 충분히 높다. 따라서 실험 05의 결론(**H30·t2·N24 진동 기준 통과**)이 바뀌지 않는다.

## 4. 참고 사항
- Mechanical이 형상(CAD)에서 계산한 부피는 2.469×10⁻⁴ m³(667 g)로, SpaceClaim 값 2.395×10⁻⁴ m³와 3% 다르다. 해석에 쓰이는 값은 메시로 계산한 솔버 질량 646.7 g이다. 이 값은 이론값(벽 955 mm² + 핀 24×60 mm²) × 100 mm × 2700 kg/m³ = 647 g과 일치한다. 따라서 이 차이는 결과에 영향이 없다.
- 계산이 끝난 뒤 Mechanical에 "An unknown error occurred during solution" 메시지가 남고 Solution 상태가 "Solve Required"로 표시된다. 그러나 솔버 출력은 정상 종료(RUN COMPLETED)이고 결과 파일이 만들어졌다. 진동수와 진동 모양도 Mechanical 안에서 정상적으로 읽혔다. 원인은 확인하지 못했다(한글 경로 관련으로 추정).
- 솔버 경고는 두 가지다. 하나는 요소 모양 검사가 꺼져 있다는 Workbench 기본 알림이고, 다른 하나는 메모리 부족으로 디스크를 써서 계산했다는 성능 알림이다. 결과에는 영향이 없다.

## 5. 결론
Workbench 360° 전체 모델과 MAPDL 순환 대칭 모델의 고유진동수가 0.2% 안에서 일치한다. 실험 05의 진동 결과와 최종 추천(H30·t2·N24, 1774~1777 Hz)이 독립된 두 번째 방법으로 확인되었다.

## 6. 파일
| 파일 | 내용 |
|---|---|
| `scripts/sc_housing_geometry.py` | SpaceClaim 형상 스크립트 (끝면 핀 뿌리 경계 새기기 포함) |
| `scripts/wb_exp06.wbjn` | Workbench 저널 (재료, 형상, Mechanical 실행) |
| `scripts/mech_exp06.py` | Mechanical 스크립트 (메시, 고정, 모드 30개, 그림) |
| `scripts/compare_mapdl.py` | 실험 05 결과와 비교 → `results/wb_vs_mapdl_modes.csv` |
| `geometry/housing_H30_t2_N24.stp`, `.scdocx` | 형상 |
| `wb_project/exp06_wb.wbpj` | Workbench 프로젝트 (결과 포함, GUI로 열기) |
| `images/` | 메시, 고정 조건, 모드 1·2·25 그림 |
| `logs/` | 저널 로그, SpaceClaim 로그, 솔버 출력 |

실행 방법:
```powershell
$e = "$env:FIN_CAE_ROOT\Experiment_06_Workbench_Modal"   # FIN_CAE_ROOT = 저장소 폴더 (docs/02 참고)
& 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\scdm\SpaceClaim.exe' /RunScript="$e\scripts\sc_housing_geometry.py" /Headless=True /Splash=False /Welcome=False /ExitAfterScript=True
& 'C:\Program Files\ANSYS Inc\ANSYS Student\v261\Framework\bin\Win64\RunWB2.exe' -I -R "$e\scripts\wb_exp06.wbjn"
python scripts\compare_mapdl.py
```
