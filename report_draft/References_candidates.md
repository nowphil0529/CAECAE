# 참고문헌 후보와 근거 점검 (2026-12-02 웹 검색)

> 리포트에 넣기 전에 원문을 직접 확인한다. "확인됨" = 검색에서 숫자까지 확인, "확인 필요" = 원문을 못 봄.

## 1. 근거별 정리

| 항목 | 우리 값 | 찾은 근거 | 상태 | 리포트 처리 |
|---|---|---|---|---|
| Al6061-T6 E | 68.9 GPa | ASM/MatWeb 데이터시트: 68.9 GPa (인장·압축 평균, typical) | 확인됨 | 인용 |
| Al6061-T6 항복강도 | 276 MPa | ASM/MatWeb: 276 MPa (typical) | 확인됨 | 인용. 데이터시트에 "typical, NOT FOR DESIGN" 표기 → 한계에 한 줄 |
| Al6061-T6 k | 167 W/m·K | ASM 데이터시트(Aerospace Metals 사본): 167 W/m·K at 25 °C | 확인됨 | 인용 |
| Al6061-T6 ρ, ν, α | 2700, 0.33, 23.6e-6 | 같은 ASM 데이터시트에 있는 값 (검색 요약에는 미표시) | 확인 필요 | 데이터시트에서 확인 후 인용 |
| 방사율 | 0.1 | 산화 알루미늄 약 0.11 (Engineering Toolbox, Engineers Edge), 0.1~0.2 범위 | 2차 자료 | **1차 근거는 우리 Kim 재현 역산(0.09~0.18)**. 교과서(Incropera 부록 표)로 보강 |
| 가진 2f_e | 800 Hz | 반경 방향 전자기력이 PMSM 진동·소음의 주원인이라는 문헌은 있음. 2f_e를 명시한 문장은 검색 요약에서 확인 못 함 | 확인 필요 | Gieras 교과서에서 확인 후 인용, 못 하면 "가정" |
| 1.3배 여유 | 1040 Hz | API 618: ±20 % 분리 여유(2차 요약), 실무 관행 ±20~25 %, 보수적으로 2배 | 2차 자료 | "흔히 쓰는 ±20 %보다 보수적인 30 %" + 가변속 + 증폭 2.4배(우리 계산)로 설명 |
| 80 °C | 80 °C | **근거 못 찾음.** 엔코더·모터 케이스 한계는 보통 120~125 °C, 85 °C는 주로 보관 온도 | 없음 | **"설계 요구사항(가정)"으로 명시.** 이전에 생각한 "전자부품 85 °C 정격" 근거는 검색 결과와 맞지 않아 쓰지 않는다 |
| 40 W, 6000 rpm, 극쌍 4 | | 근거 없음 (사용자도 원래 근거 모름) | 없음 | "대표 운전 조건(가정)"으로 명시 |

## 2. 참고문헌 목록 (번호 스타일 초안)

1. H. J. Kim, B. H. An, J. Park, D.-K. Kim, "Experimental study on natural convection heat transfer from horizontal cylinders with longitudinal plate fins," *Journal of Mechanical Science and Technology*, vol. 27, no. 2, pp. 593–599, 2013, doi: 10.1007/s12206-012-1236-3.
2. M. Grabowski et al., "Numerical simulation and experimental verification of heat transfer from a finned housing of an electric motor," *Energy Conversion and Management*, vol. 125, pp. 91–96, 2016, doi: 10.1016/j.enconman.2016.05.038.
3. T. L. Bergman, A. S. Lavine, F. P. Incropera, D. P. DeWitt, *Fundamentals of Heat and Mass Transfer*, 7th ed. Wiley, 2011. (핀 이론, Boussinesq, Ra, 방사율 부록) `[판 확인]`
4. ASM Aerospace Specification Metals, "Aluminum 6061-T6; 6061-T651," material data sheet (MatWeb). (E, 항복강도, k, ρ, ν, α)
5. J. F. Gieras, C. Wang, J. C. Lai, *Noise of Polyphase Electric Motors*. CRC Press, 2006. (반경 방향 전자기력과 주파수) `[2f_e 내용 확인 필요]`
6. American Petroleum Institute, API Standard 618, *Reciprocating Compressors for Petroleum, Chemical, and Gas Industry Services*. (±20 % 분리 여유) `[원문 확인 필요, 못 하면 빼기]`
7. Ansys Inc., *Ansys 2026 R1 Help: Mechanical APDL Cyclic Symmetry Analysis Guide; Element Reference (SOLID186); Fluent Theory Guide (Boussinesq model, Discrete Ordinates radiation)*.

선배 리포트처럼 인용과 관계없는 논문(예: 동맥 모델로 Hooke 법칙 인용)은 넣지 않는다.

## 3. 검색에서 본 자료 (원문 확인용 링크)

- ASM 6061-T6 데이터시트 사본: https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T6-6061-T651.pdf
- NIST 6061-T6 물성: https://trc.nist.gov/cryogenics/materials/6061%20Aluminum/6061_T6Aluminum_rev.htm
- PMSM 소음·진동 해석 모델 (Politecnico di Milano): https://re.public.polimi.it/retrieve/594ea4b4-ccd4-4f3c-b6d2-d82222b42fdb/Noise_and_vibration_of_permanent_magnet_synchronous_electric_motors_A_simplified_analytical_model.pdf
- 분리 여유 관행 (Ansys 도움말, Harmonic Separation Margin): https://ansyshelp.ansys.com/public/Views/Secured/corp/v242/en/wb_sim/ds_rotordynamics_extension_hsm.html
- 알루미늄 방사율 표: https://www.engineeringtoolbox.com/radiation-heat-emissivity-aluminum-d_433.html , https://engineersedge.com/heat_transfer/hemispherical_emissivities_13920.htm
- 엔코더 온도 한계 (Encoder Products, TB 527): https://encoder.co.uk/core/files/encoder/uploads/files/TB_527.pdf
