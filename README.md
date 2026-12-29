# 주차 탑뷰 복원 연구 현황

fisheye 카메라 4대 기반 parking topview reconstruction 연구 현황 대시보드.

- 일반용: `index.html` — 비전공자용. 주행 영상, 기존 화면과 새 화면 비교, 바닥·물체 판정, 남은 문제 장면, 늘어짐 계산기, 용어 풀이
- 연구자용: `research.html` — 같은 순간의 top view 네 가지 비교, 남은 문제 장면, 합성 장면 정답 비교, 구조도, 단계별 기록, 데이터·레퍼런스

기준일 2026-12-29. 현재 단계: P5 Solv3R top view. 먼저 본 위치가 틀렸을 때 나중 영상으로 고치는 방법을 시험 중.

## 연구 흐름

```mermaid
flowchart LR
  P1["P1 On-the-fly GS<br/>AVM보다 흐려 종료"] --> P2["P2 ground canvas<br/>장애물 모양 확인 불가"]
  P2 --> P3["P3 실제 주차장 바닥 지도<br/>키프레임당 약 2.0초"]
  P3 --> P4["P4 STORM fisheye<br/>4대 합치면 선이 두 줄"]
  P4 --> P5["P5 Solv3R<br/>바닥과 물체를 나눠 기억"]
  style P5 fill:#e8f3ff,stroke:#3182f6
```

## 현재 시스템 구조 (P5)

```mermaid
flowchart LR
  I["fisheye 4대"] --> U["카메라마다 한 장으로 펴기<br/>504 × 378, 가로 126°"]
  U --> S["Solv3R<br/>가중치 고정"]
  S --> C["바닥 / 물체 분류"]
  C --> F["바닥: 차가 놓인 평면에 색칠"]
  C --> O["물체: 이동 전후 사진으로<br/>거리 고치기 → 번호 붙여 기억"]
  F --> T["top view"]
  O --> T
  classDef changed stroke:#3182f6,stroke-width:2px
  class U,C,F,O changed
```

파란 테두리: Solv3R에 붙인 부분.

## 페이지 구성

```mermaid
flowchart TB
  subgraph G["index.html 일반용"]
    g1[주행 영상] --> g2[결과: 화면 비교 · 바닥/물체 판정] --> g3[남은 문제 · 다음 할 일] --> g4[만드는 순서] --> g5[기존 화면 · 늘어짐 계산기] --> g6[지나온 길] --> g7[용어 풀이]
  end
  subgraph R["research.html 연구자용"]
    res1[주행 영상] --> res2[결과: 같은 순간 비교] --> res3[남은 문제 · 다음 할 일] --> res4[정답과 비교: 합성 장면] --> res5[구조도] --> res6[기존 화면 · 수식] --> res7[진행 경과 P1–P5] --> res8[데이터 · 레퍼런스 탭]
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
│   ├── explorer.json     # 같은 순간의 top view 비교
│   └── references.json   # 관련 연구 및 데이터셋 레퍼런스
├── assets/
│   ├── css/              # 토큰, 기본 스타일, 컴포넌트
│   └── js/               # 탭, 검색·필터·페이지네이션, 계산기, 화면 비교, drawer
├── media/                # 그림, 주행 영상·정지 화면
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
- 합성 장면 그림: 자체 제작한 합성 주차장. 연구자용 페이지의 "정답과 비교" 두 개에만 사용
- P4 학습 데이터: KITTI-360 (Liao et al., TPAMI 2022). 원본 영상은 싣지 않음
- 글꼴: Pretendard (SIL OFL), 수식: KaTeX (MIT), CDN으로 불러옴
