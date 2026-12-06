# 주차 탑뷰 복원 연구 현황

fisheye 카메라 4대 기반 parking topview reconstruction 연구 현황 대시보드.

- 일반용: `index.html` — 비전공자용. 늘어짐 계산기, KITTI-360 학습 전후 비교 슬라이더, 용어 풀이
- 연구자용: `research.html` — 시스템 구조도, STORM 논문 그림 대조, 수식, AVM-SLAM top view 결과 비교기, 단계별 기록, 데이터·레퍼런스

기준일 2026-12-03. 현재 단계: P4 STORM fisheye 적용, 5단계 중 3단계(AVM-SLAM top view 거리 어긋남 확인).

## 연구 흐름

```mermaid
flowchart LR
  P1["P1 On-the-fly GS<br/>AVM보다 흐려 종료"] --> P2["P2 ground canvas<br/>장애물 모양 확인 불가"]
  P2 --> P3["P3 실제 주차장 ghv<br/>SAM 3 · 1,521 ms"]
  P3 --> P4["P4 STORM fisheye<br/>KITTI-360 학습 · top view"]
  P4 --> S4["4단계 축척 확인"] --> S5["5단계 전체 처리 시간"]
  style P4 fill:#e8f3ff,stroke:#3182f6
  style S4 stroke-dasharray: 4 3
  style S5 stroke-dasharray: 4 3
```

## 현재 시스템 구조 (P4)

```mermaid
flowchart LR
  I["train: KITTI-360 fisheye 2대 × 4시점<br/>test: AVM-SLAM fisheye 4대 × 4시점"] --> R["Plücker 광선<br/>fisheye 렌즈 식"]
  R --> T["STORM-B/8 Transformer<br/>KITTI-360 fine-tuning"]
  T --> G["픽셀별 3DGS<br/>광선 방향 거리"]
  G --> M["목표 시각 t′로 이동·합침"]
  M --> F["fisheye render 3DGUT"] --> L["loss: 영상 + LiDAR 거리"]
  M --> B["정사영 top view render"]
  classDef changed stroke:#3182f6,stroke-width:2px
  class R,G,F,L changed
```

파란 테두리: 바꾼 부분.

## 페이지 구성

```mermaid
flowchart TB
  subgraph G["index.html 일반용"]
    g1[현재 단계 · 결과 3줄] --> g2[문제: GT AVM 늘어짐] --> g3[늘어짐 계산기] --> g4[새 방식 구조도] --> g5[지나온 길] --> g6[학습 전후 비교 슬라이더] --> g7[한계 · 다음 할 일] --> g8[용어 풀이]
  end
  subgraph R["research.html 연구자용"]
    res1[현재 결과 3줄 · Figure] --> res2[문제 · 수식] --> res3[시스템 구조도 · loss] --> res4[STORM 논문 그림 대조] --> res5[진행 경과 P1–P4] --> res6[현재 단계 · 오차 차트 · 한계] --> res7[AVM-SLAM 결과 비교기] --> res8[결과 자료 탭] --> res9[데이터 · 레퍼런스 탭]
  end
  G <-. 화면 전환 .-> R
```

## 저장소 구조

```
.
├── index.html            # 빌드 결과: 일반용
├── research.html         # 빌드 결과: 연구자용
├── data/
│   ├── dashboard.json    # 연구자용 문구·수치·단계·그림 목록
│   ├── general.json      # 일반용 문구·용어
│   ├── explorer.json     # AVM-SLAM top view 결과 비교기
│   └── references.json   # 관련 연구 및 데이터셋 레퍼런스
├── assets/
│   ├── css/              # 토큰, 기본 스타일, 컴포넌트
│   └── js/               # 탭, 검색·필터·페이지네이션, 계산기, 비교기, drawer
├── media/                # 그림, top view 영상·정지 화면, paper/
├── tools/                # data/*.json → HTML 빌드 스크립트
└── docs/DESIGN.md        # 토큰 값, 대비 측정, 문체 규칙
```

## 갱신

```bash
# 1. data/*.json 수정 (문구 안 **굵게**는 <strong>으로 변환)
# 2. 빌드 (표준 라이브러리만 사용)
python3 tools/build.py
# 3. 로컬 확인
python3 -m http.server 8765   # http://127.0.0.1:8765/
```

## 자료 출처와 범위

- 실제 주차장 그림·영상: AVM-SLAM 공개 데이터셋 (Li et al., IROS 2024)
- 학습 데이터: KITTI-360 (Liao et al., TPAMI 2022) — train 2개 · val 1개 · test 1개
- STORM 그림: Yang et al., STORM, ICLR 2025, Fig. 1 및 식 (1)·(2)
- 글꼴: Pretendard (SIL OFL), 수식: KaTeX (MIT), CDN으로 불러옴
