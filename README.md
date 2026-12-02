# 주차 탑뷰 복원 연구 현황

차량 어안 카메라 4대 영상만으로 자차 주변 12 × 12 m 탑뷰를 복원하는 연구의 현황 대시보드다.

- 일반용: `index.html` — 비전공자용. 직접 움직여 보는 늘어짐 계산기, AVM과 결과 비교 슬라이더, 용어 풀이
- 연구자용: `research.html` — 시스템 구조도, STORM 논문 그림 대조, 수식, 체크포인트 × 장면 결과 비교기, 단계별 기록, 레퍼런스

기준일 2026-12-02. 현재 단계: P4 STORM 어안 적용, 6단계 중 3단계(Blender fine-tuning).

## 연구 흐름

```mermaid
flowchart LR
  P0["P0 합성 데이터셋<br/>Blender 6장면 · GT"] --> P1["P1 On-the-fly GS<br/>SSIM < AVM → 종료"]
  P1 --> P2["P2 ground canvas<br/>+ 장애물 분리"]
  P2 --> P3["P3 실제 주차장 ghv<br/>SAM 3 · 1,521 ms"]
  P3 --> P4["P4 STORM 어안<br/>feed-forward 3DGS"]
  P4 --> S4["4단계 탑뷰 render"] --> S5["5단계 실데이터 학습"] --> S6["6단계 처리 시간"]
  style P4 fill:#e8f3ff,stroke:#3182f6
  style S4 stroke-dasharray: 4 3
  style S5 stroke-dasharray: 4 3
  style S6 stroke-dasharray: 4 3
```

## 현재 시스템 구조 (P4)

```mermaid
flowchart LR
  I["어안 4대 × 문맥 4시점<br/>144 × 192 + rig 보정"] --> R["Plücker 광선<br/>(cameras.py · rays.py)"]
  R --> T["STORM-B/8 Transformer<br/>Waymo pretrained"]
  T --> G["픽셀별 3DGS<br/>depth = 광선 거리 (model.py · rig.py)"]
  G --> M["목표 시각 t′로 이동·합침"]
  M --> F["fisheye render 3DGUT<br/>(render.py)"] --> L["loss: RGB + depth + LPIPS<br/>(losses.py)"]
  M -.-> B["정사영 탑뷰 12 × 12 m<br/>(4단계 예정)"]
  classDef changed stroke:#3182f6,stroke-width:2px
  class R,G,F,L changed
```

파란 테두리는 STORM 원본에서 바꾼 모듈이다. 원본 코드는 고치지 않고 별도 모듈로 덮어썼다.

## 페이지 구성

```mermaid
flowchart TB
  subgraph G["index.html 일반용"]
    g1[현재 단계 · 숫자 3개] --> g2[문제: AVM 늘어짐] --> g3[늘어짐 계산기] --> g4[새 방식 구조도] --> g5[결과 비교 슬라이더] --> g6[지나온 길] --> g7[다음 할 일 · 모르는 것] --> g8[용어]
  end
  subgraph R["research.html 연구자용"]
    r1[KPI · 근거 그림 패널] --> r2[문제 · 수식] --> r3[시스템 구조도 · loss] --> r4[STORM 논문 그림 대조] --> r5[진행 경과 P0–P4] --> r6[현재 단계 · 차트] --> r7[결과 비교기] --> r8[결과 자료] --> r9[데이터 · 다음 작업] --> r10[레퍼런스 검색]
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
│   ├── general.json      # 일반용 문구·수치·용어
│   ├── explorer.json     # 결과 비교기: 장면 × 체크포인트 지표
│   └── references.json   # 레퍼런스 28건 (링크 전수 확인)
├── assets/
│   ├── css/tokens.css    # 디자인 토큰 (primitive → semantic)
│   ├── css/base.css      # 문서 기본값
│   ├── css/components.css
│   └── js/app.js         # 거르기·검색, 사이드 패널, 계산기, 비교기, 수식
├── media/                # mp4 + poster jpg, 그림, explorer/, paper/
├── tools/build.py        # data/*.json → index.html, research.html
└── docs/DESIGN.md        # 토큰 값, 대비 측정, 문체 규칙
```

## 갱신

```bash
# 1. data/*.json 수정 (문구 안 **굵게** 는 <strong>이 됨)
# 2. 빌드 (표준 라이브러리만 사용)
python3 tools/build.py
# 3. 로컬 확인
python3 -m http.server 8765   # http://127.0.0.1:8765/
```

## 자료 출처와 범위

- 합성 데이터 영상·그림: 자체 제작(Blender)
- 실제 주차장 그림: AVM-SLAM 공개 데이터셋(Li et al., IROS 2024)으로 만든 결과
- STORM 그림: Yang et al., ICLR 2025, Fig. 1 일부와 식 (1)·(2), 출처 표기
- AI Hub, FB-SSEM 원본 영상은 싣지 않는다
- 글꼴: Pretendard (SIL OFL), 수식: KaTeX (MIT), CDN으로 불러옴
