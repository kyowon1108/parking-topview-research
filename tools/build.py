#!/usr/bin/env python3
"""data/*.json -> index.html(일반용), research.html(연구자용)

표준 라이브러리만 쓴다. 실행: python3 tools/build.py
현황을 고칠 때는 data/*.json만 고치고 다시 실행한다.
문구 안의 **굵게** 는 <strong>으로 바뀐다.
"""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name: str) -> dict:
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


D = load("dashboard.json")   # 연구자용
G = load("general.json")     # 일반용
R = load("references.json")
X = load("explorer.json")   # 결과 비교기

STATUS_LABEL = {
    "done": "완료",
    "active": "진행 중",
    "todo": "예정",
    "hold": "보류",
    "closed": "종료",
    "risk": "미달",
}


def e(s) -> str:
    return escape(str(s), quote=True)


def rich(s) -> str:
    """escape 후 **x** 를 <strong>x</strong>로."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s))


def tex(src: str, display: bool = True) -> str:
    """KaTeX가 읽을 수식 자리. JS가 없으면 LaTeX 원문이 보인다."""
    tag = "div" if display else "span"
    return f'<{tag} class="math{" math--block" if display else ""}" data-tex="{e(src)}" data-display="{str(display).lower()}">{e(src)}</{tag}>'


def badge(status: str, label: str | None = None) -> str:
    return f'<span class="badge badge--{e(status)}">{e(label or STATUS_LABEL[status])}</span>'


# ====================================================================== shell
NAV = {
    "general": [("problem", "문제"), ("try", "직접 보기"), ("how", "새 방식"), ("journey", "지나온 길"), ("results", "결과"), ("next", "남은 과제")],
    "research": [("problem", "문제"), ("structure", "구조도"), ("paper", "논문 그림"), ("phases", "진행 경과"), ("current", "현재 단계"), ("explorer", "결과 비교기"), ("media", "결과 자료"), ("data", "데이터"), ("refs", "레퍼런스")],
}


def shell(audience: str, title: str, description: str, body: str) -> str:
    nav = "".join(f'<li><a href="#{k}">{e(v)}</a></li>' for k, v in NAV[audience])
    up = e(D["meta"]["updated"])
    if audience == "general":
        footer = (
            f'<p>기준일 <time datetime="{up}">{up}</time>. 수치는 연구 기록의 실측값이다.</p>'
            '<p>가상 주차장 영상은 직접 만들었다. 실제 주차장 그림은 공개된 영상 자료(AVM-SLAM, 2024년 발표)로 만들었다. 외부 영상 자료(AI Hub, FB-SSEM)의 원본은 싣지 않는다.</p>'
            '<p>방법과 수치의 자세한 내용은 <a href="research.html">연구자용 페이지</a>에 있다.</p>'
        )
    else:
        footer = (
            f'<p>기준일 <time datetime="{up}">{up}</time>. 수치는 연구 기록(PLAN.md, CHANGES.md, evidence)의 실측값이다.</p>'
            '<p>합성 데이터 영상은 자체 제작물이다. 실제 주차장 그림은 AVM-SLAM 공개 데이터셋(Li et al., IROS 2024)으로 만들었다. AI Hub와 FB-SSEM 원본 영상은 싣지 않는다.</p>'
            f'<p><a href="{e(D["meta"]["repo"])}" rel="noopener">GitHub 저장소</a> · 갱신: <code>data/*.json</code> 수정 후 <code>python3 tools/build.py</code></p>'
        )
    glossary_btn = '<button type="button" class="header-btn" data-drawer="glossary-list" data-drawer-title="용어 풀이">용어 풀이</button>' if audience == "general" else ""
    switch = (
        f'<a class="switch__item" href="index.html"{" aria-current=\"page\"" if audience == "general" else ""}>일반용</a>'
        f'<a class="switch__item" href="research.html"{" aria-current=\"page\"" if audience == "research" else ""}>연구자용</a>'
    )
    return f"""<!doctype html>
<html lang="ko" dir="ltr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="theme-color" content="#ffffff">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
  <link rel="stylesheet" href="assets/css/tokens.css">
  <link rel="stylesheet" href="assets/css/base.css">
  <link rel="stylesheet" href="assets/css/components.css">
  <script src="assets/js/app.js" defer></script>
</head>
<body data-audience="{audience}">
  <a class="skip-link" href="#main">본문으로 건너뛰기</a>
  <header class="site-header">
    <div class="site-header__inner">
      <a class="brand" href="#top">주차 탑뷰 연구</a>
      <nav class="site-nav" aria-label="이 페이지의 섹션"><ul>{nav}</ul></nav>
      {glossary_btn}
      <nav class="switch" aria-label="읽는 사람에 맞춘 보기">{switch}</nav>
    </div>
  </header>
  <main id="main">
{body}
  </main>
  <dialog class="drawer" aria-labelledby="drawer-title">
    <div class="drawer__head"><h2 class="drawer__title" id="drawer-title">자료</h2><button type="button" class="drawer__close" data-drawer-close>닫기</button></div>
    <div class="drawer__body" data-drawer-body></div>
  </dialog>
  <footer class="site-footer">
    <div class="container site-footer__inner">
      {footer}
    </div>
  </footer>
</body>
</html>
"""


def section(sid: str, eyebrow: str, title: str, inner: str, lead: str = "", subtle: bool = False) -> str:
    lead_html = f'<p class="section__lead">{rich(lead)}</p>' if lead else ""
    return f"""
<section class="section{' section--subtle' if subtle else ''}" id="{sid}" aria-labelledby="{sid}-title">
  <div class="container">
    <p class="eyebrow">{e(eyebrow)}</p>
    <h2 class="section__title" id="{sid}-title">{e(title)}</h2>
    {lead_html}
    <div class="section__body">{inner}</div>
  </div>
</section>"""


# ====================================================================== shared parts
def video_tag(src: str, poster: str, alt: str) -> str:
    return (
        f'<video class="media-frame" src="{e(src)}" poster="{e(poster)}" aria-label="{e(alt)}" '
        f'muted loop playsinline controls preload="none" data-autoplay></video>'
    )


def media_body(m: dict) -> str:
    if m["kind"] == "video":
        return video_tag(m["src"], m["poster"], m["alt"])
    if m["kind"] == "image":
        return (
            f'<a class="media-link" href="{e(m["src"])}" aria-label="{e(m["title"])}: 원본 크기로 열기">'
            f'<img class="media-frame" src="{e(m["src"])}" alt="{e(m["alt"])}" loading="lazy" decoding="async"></a>'
        )
    if m["kind"] == "pair":
        cells = "".join(
            f'<figure class="pair__cell"><img class="media-frame" src="{e(i["src"])}" alt="{e(i["alt"])}" '
            f'loading="lazy" decoding="async"><figcaption class="pair__label">{e(i["label"])}</figcaption></figure>'
            for i in m["items"]
        )
        return f'<div class="pair">{cells}</div>'
    raise ValueError(m["kind"])


def media_card(m: dict, phase_label: str = "") -> str:
    wide = " media-card--wide" if m.get("wide") else ""
    mid = f' id="m-{e(m["id"])}"' if m.get("id") else ""
    phase = f'<p class="media-card__phase">{e(phase_label)}</p>' if phase_label else ""
    return f"""
<article class="media-card{wide}"{mid}>
  <div class="media-card__visual">{media_body(m)}</div>
  <div class="media-card__text">
    {phase}
    <h3 class="media-card__title">{e(m["title"])}</h3>
    <p class="media-card__caption">{rich(m["caption"])}</p>
    <p class="media-card__source">출처: {e(m["source"])}</p>
  </div>
</article>"""


def progress_bar(stages: list[dict]) -> str:
    steps = "".join(
        f'<li class="progress__step progress__step--{e(st["status"])}" title="{st["n"]}단계 {e(st["title"])}"><span class="visually-hidden">{st["n"]}단계 {e(st["title"])}: {STATUS_LABEL[st["status"]]}</span></li>'
        for st in stages
        if st["n"] > 0
    )
    return f'<ol class="progress" aria-label="6단계 진행 상황">{steps}</ol>'


def kpi_card(k: dict, label_map: dict | None = None) -> str:
    tone_label = k.get("tone_label") or (label_map or {}).get(k["tone"], STATUS_LABEL.get(k["tone"], ""))
    unit = f'<span class="kpi__unit">{e(k["unit"])}</span>' if k["unit"] else ""
    evidence = (
        f'<button type="button" class="kpi__more" data-drawer="m-{e(k["evidence"])}" data-drawer-title="{e(k["label"])}: 근거">근거 그림 보기</button>'
        if k.get("evidence") else ""
    )
    before_label = (
        f'<span class="kpi__before-label">{e(k["before_label"])}</span>' if k.get("before_label") else '<span class="visually-hidden">이전 값 </span>'
    )
    before_html = (
        f'<span class="kpi__before">{before_label}<span class="kpi__before-num">{e(k["before"])}</span></span><span class="kpi__arrow" aria-hidden="true">→</span>'
        if k.get("before") else ""
    )
    better = ""
    if "direction" in k:
        better = " · " + ("낮을수록 좋음" if k["direction"] == "down" else "높을수록 좋음")
    return f"""
<li class="kpi">
  <div class="kpi__head">
    <h3 class="kpi__label">{e(k["label"])}</h3>
    {badge(k["tone"], tone_label)}
  </div>
  <p class="kpi__value">
    {before_html}
    <span class="kpi__after"><span class="visually-hidden">현재 값 </span>{e(k["after"])}</span>{unit}
  </p>
  <p class="kpi__context">{e(k["context"])}{better}</p>
  <p class="kpi__note">{rich(k["note"])}</p>
  {evidence}
</li>"""


def diagram(dg: dict) -> str:
    rows = []
    for r in dg["rows"]:
        nodes = []
        for i, n in enumerate(r["nodes"]):
            mark = n.get("mark", "")
            module = f'<p class="node__module"><code>{e(n["module"])}</code></p>' if n.get("module") else ""
            flag = {"changed": "바꾼 부분", "planned": "예정", "risk": "문제"}.get(mark, "")
            flag_html = f'<span class="node__flag">{flag}</span>' if flag else ""
            lines = "".join(f"<li>{rich(x)}</li>" for x in n.get("lines", []))
            if i:
                nodes.append('<li class="flow__arrow" aria-hidden="true"></li>')
            nodes.append(
                f"""<li class="node{' node--' + mark if mark else ''}">
  <p class="node__tag">{e(n["tag"])}{flag_html}</p>
  <h4 class="node__title">{rich(n["title"])}</h4>
  <ul class="node__lines">{lines}</ul>
  {module}
</li>"""
            )
        tone = f' flow--{r["tone"]}' if r.get("tone") else ""
        rows.append(f'<div class="flow{tone}"><h3 class="flow__label">{e(r["label"])}</h3><ol class="flow__nodes">{"".join(nodes)}</ol></div>')
    sources = ""
    if dg.get("sources"):
        items = "".join(f'<li><strong>{e(s["name"])}</strong><span>{e(s["role"])}</span></li>' for s in dg["sources"])
        sources = f'<div class="flow-sources"><h3 class="flow__label">{e(dg["sources_title"])}</h3><ul>{items}</ul></div>'
    legend = ""
    if any(n.get("mark") == "changed" for r in dg["rows"] for n in r["nodes"]):
        legend = (
            '<ul class="legend legend--diagram" aria-label="구조도 범례">'
            '<li><span class="legend__box legend__box--changed" aria-hidden="true"></span>파란 테두리: 바꾼 부분</li>'
            + ('<li><span class="legend__box legend__box--planned" aria-hidden="true"></span>점선: 예정</li>' if any(n.get("mark") == "planned" for r in dg["rows"] for n in r["nodes"]) else "")
            + "</ul>"
        )
    loss = ""
    if dg.get("loss_tex"):
        loss = f'<div class="flow flow--eq"><h3 class="flow__label">학습 loss</h3>{tex(dg["loss_tex"])}<p class="eq__note">{rich(dg["loss_note"])}</p></div>'
    return f'<figure class="diagram">{legend}{"".join(rows)}{loss}{sources}</figure>'


def explain(title: str, body: str) -> str:
    """일반용 중간 설명 상자."""
    return f'<aside class="explain" aria-label="{e(title)}"><p class="explain__title">{e(title)}</p><div class="explain__body">{body}</div></aside>'


# ====================================================================== general page
def stretch_calculator() -> str:
    """AVM 늘어짐 계산기. d' = d·H/(H−h)."""
    return """
<div class="calc" data-calc>
  <div class="calc__controls">
    <div class="field">
      <label for="calc-h">물체 높이 <output class="field__value" for="calc-h" data-out="h">0.5 m</output></label>
      <input id="calc-h" type="range" min="0" max="1.2" step="0.05" value="0.5" data-in="h">
      <p class="field__hint">0 m는 바닥 표시, 0.5 m는 차 문 아래쪽 정도다.</p>
    </div>
    <div class="field">
      <label for="calc-H">카메라 높이 <output class="field__value" for="calc-H" data-out="H">1.0 m</output></label>
      <input id="calc-H" type="range" min="0.6" max="1.4" step="0.05" value="1.0" data-in="H">
      <p class="field__hint">실제 차량 기준 앞 카메라 약 0.66 m, 옆 카메라 약 1.0 m.</p>
    </div>
    <div class="field">
      <label for="calc-d">실제 거리 <output class="field__value" for="calc-d" data-out="d">2.0 m</output></label>
      <input id="calc-d" type="range" min="0.5" max="5" step="0.1" value="2" data-in="d">
    </div>
  </div>
  <div class="calc__result">
    <svg class="calc__svg" viewBox="0 0 520 220" role="img" aria-labelledby="calc-svg-title" data-svg>
      <title id="calc-svg-title">옆에서 본 그림: 카메라에서 물체의 한 점을 지나는 선이 바닥에 닿는 곳</title>
      <line class="calc__ground" x1="10" y1="190" x2="510" y2="190"/>
      <line class="calc__pole" data-el="pole" x1="40" y1="190" x2="40" y2="90"/>
      <circle class="calc__cam" data-el="cam" cx="40" cy="90" r="7"/>
      <line class="calc__ray" data-el="ray" x1="40" y1="90" x2="300" y2="190"/>
      <line class="calc__obj" data-el="obj" x1="160" y1="190" x2="160" y2="150"/>
      <circle class="calc__pt" data-el="pt" cx="160" cy="150" r="5"/>
      <line class="calc__stretch" data-el="stretch" x1="160" y1="196" x2="300" y2="196"/>
      <text class="calc__label" data-el="labelReal" x="160" y="212">실제 위치</text>
      <text class="calc__label calc__label--accent" data-el="labelAvm" x="300" y="212">지금 화면에 그려지는 곳</text>
    </svg>
    <p class="calc__readout" aria-live="polite" data-readout></p>
  </div>
</div>"""


def compare_slider(before: dict, after: dict) -> str:
    return f"""
<div class="compare" data-compare style="--pos:50%">
  <img class="compare__img" src="{e(before["src"])}" alt="{e(before["alt"])}" loading="lazy" decoding="async">
  <div class="compare__top"><img class="compare__img" src="{e(after["src"])}" alt="{e(after["alt"])}" loading="lazy" decoding="async"></div>
  <span class="compare__tag compare__tag--start">{e(before["label"])}</span>
  <span class="compare__tag compare__tag--end">{e(after["label"])}</span>
  <span class="compare__handle" aria-hidden="true"></span>
  <label class="visually-hidden" for="compare-range">두 화면 경계 위치</label>
  <input id="compare-range" class="compare__range" type="range" min="0" max="100" value="50" data-compare-range>
</div>"""


def general_page() -> str:
    g = G
    s = g["status"]
    storm = D["storm_stages"]
    hero = f"""
<section class="hero" id="top" aria-labelledby="hero-title">
  <div class="container hero__grid">
    <div class="hero__text">
      <p class="eyebrow">연구 현황 · 일반용</p>
      <h1 class="hero__title" id="hero-title">{e(g["meta"]["title"])}</h1>
      <p class="hero__lead">{rich(g["meta"]["lead"])}</p>
    </div>
    <div class="status-card">
      <div class="status-card__head">{badge("active", s["label"])}<p class="status-card__phase">지금 하는 일</p></div>
      <p class="status-card__now">{e(s["now"])}</p>
      <p class="status-card__step"><strong>{s["step"]}</strong> / {s["steps"]}단계</p>
      {progress_bar(s["steps_general"])}
      <p class="status-card__summary">{rich(s["summary"])}</p>
      <a class="button" href="#next">남은 과제 보기</a>
    </div>
  </div>
  <div class="container">
    <h2 class="visually-hidden">숫자로 본 현황</h2>
    <ul class="kpis kpis--3">{"".join(kpi_card(k) for k in g["kpis"])}</ul>
  </div>
</section>"""

    p = g["problem"]
    m = p["media"]
    problem = section(
        "problem", "문제", "지금 주차 화면은 무엇이 문제인가",
        f"""<p class="answer">{rich(p["title"])}</p><div class="split">
  <figure class="figure">{video_tag(m["src"], m["poster"], m["alt"])}
    <figcaption class="figure__caption">{rich(m["caption"])} <span class="figure__source">출처: {e(m["source"])}</span></figcaption></figure>
  <div class="prose"><p class="lead">{rich(p["lead"])}</p><ul class="bullets">{"".join(f"<li>{rich(x)}</li>" for x in p["points"])}</ul></div>
</div>""",
    )

    try_it = section(
        "try", "직접 보기", "지금 화면에서는 얼마나 늘어나는가",
        stretch_calculator()
        + explain(
            "계산식",
            "<p>지금 화면은 물체의 한 점을 아래 거리의 바닥에 그린다.</p>"
            + tex("\\text{그려지는 거리} = \\text{실제 거리} \\times \\frac{\\text{카메라 높이}}{\\text{카메라 높이} - \\text{점의 높이}}")
            + "<p>"
            "점의 높이가 카메라 높이에 가까워질수록 아래쪽 빼기 값이 0에 가까워져, 그려지는 거리가 끝없이 멀어진다. 카메라보다 높은 부분은 바닥 어디에도 그려지지 않는다.</p>",
        ),
        lead="슬라이더를 움직이면 옆에서 본 그림과 숫자가 바로 바뀐다.",
        subtle=True,
    )

    how = section(
        "how", "새 방식", "새 방식은 무엇이 다른가",
        f'<p class="answer">{rich(g["diagram"]["title"])}</p>' + diagram(g["diagram"])
        + explain(
            "3D를 왜 먼저 만드는가",
            "<p>주차 화면은 차와 벽까지의 <strong>거리가 정확해야</strong> 한다. 사진처럼 보이게 새로 그리는 방법도 있지만, 그러면 거리가 맞는지 확인할 수 없다. "
            "3D 모양을 먼저 만들면 어느 방향에서 봐도 같은 거리가 나오고, 정답과의 오차를 숫자로 비교할 수 있다.</p>",
        ),
        lead=g["diagram"]["lead"],
    )

    pair = g["media"][0]
    results = section(
        "results", "결과", "지금까지 확인된 결과는 무엇인가",
        compare_slider(pair["items"][0], pair["items"][1])
        + f'<p class="figure__caption">{rich(pair["caption"])} <span class="figure__source">출처: {e(pair["source"])}</span></p>'
        + '<div class="media-grid media-grid--2">' + "".join(media_card(x) for x in g["media"][1:]) + "</div>",
        lead="가운데 손잡이를 좌우로 끌면 두 화면을 겹쳐 비교할 수 있다. 키보드의 왼쪽·오른쪽 화살표로도 움직일 수 있다.",
        subtle=True,
    )

    journey_items = "".join(
        f"""<li class="journey__item journey__item--{e(j["status"])}">
  <div class="journey__head"><span class="journey__period">{e(j["period"])}</span>{badge(j["status"])}</div>
  <h3 class="journey__title">{e(j["title"])}</h3>
  <p class="journey__text">{rich(j["text"])}</p>
</li>"""
        for j in g["journey"]
    )
    journey = section(
        "journey", "지나온 길", "어떤 방법을 거쳐 왔나",
        f'<ol class="journey">{journey_items}</ol>'
        + explain(
            "왜 방법을 계속 바꿨나",
            "<p>단계마다 가상 주차장의 정답과 비교해 <strong>지금 화면보다 나은지</strong>를 숫자로 확인했다. 나아지지 않으면 원인을 찾아 다음 방법으로 넘어갔다. "
            "10월 첫 방식은 지금 화면보다 흐렸고, 11월 방식은 차 모양을 반쯤만 잡았으며 계산도 느렸다.</p>",
        ),
    )

    tasks = "".join(
        f'<li class="task"><span class="task__n" aria-hidden="true">{i}</span><div><h3 class="task__title">{e(t["title"])}</h3><p class="task__detail">{rich(t["detail"])}</p></div></li>'
        for i, t in enumerate(g["next"], 1)
    )
    limits = "".join(f"<li>{rich(x)}</li>" for x in g["limits"])
    nxt = section(
        "next", "남은 과제", "남은 과제와 아직 확인하지 못한 것",
        f'<div class="two-col two-col--flush"><div class="panel"><h3 class="panel__title">다음 할 일</h3><ol class="tasks">{tasks}</ol></div>'
        f'<div class="panel panel--muted"><h3 class="panel__title">아직 확인하지 못한 것</h3><ul class="bullets">{limits}</ul></div></div>',
        subtle=True,
    )

    gl = "".join(
        f'<div class="gloss__item" id="g-{i}"><dt>{e(x["term"])}</dt><dd>{rich(x["def"])}</dd></div>'
        for i, x in enumerate(g["glossary"])
    )
    glossary = section(
        "glossary", "용어", "이 페이지에 나오는 말은 무슨 뜻인가",
        f'<dl class="gloss" id="glossary-list">{gl}</dl><p class="section__note">수치와 방법의 자세한 내용은 <a href="research.html">연구자용 페이지</a>에 있다.</p>',
    )
    body = hero + problem + try_it + how + journey + results + nxt + glossary
    return shell("general", f'{g["meta"]["title"]} · 연구 현황', g["meta"]["lead"], body)


# ====================================================================== research page
MEDIA = {m["id"]: m for m in D["media"]}


def phase_item(p: dict) -> str:
    did = "".join(f"<li>{rich(x)}</li>" for x in p["did"])

    def thumb_src(m):
        return m.get("poster") or m.get("src") or m["items"][1]["src"]

    thumbs = "".join(
        f'<li><a class="thumb" href="#m-{e(mid)}" data-drawer="m-{e(mid)}" data-drawer-title="{e(p["id"])} · {e(MEDIA[mid]["title"])}"><img src="{e(thumb_src(MEDIA[mid]))}" alt="" loading="lazy" decoding="async"><span>{e(MEDIA[mid]["title"])}</span></a></li>'
        for mid in p["media"]
    )
    return f"""
<li class="phase phase--{e(p["status"])}" id="phase-{e(p["id"])}">
  <div class="phase__rail" aria-hidden="true"><span class="phase__dot"></span></div>
  <article class="phase__card">
    <header class="phase__head">
      <p class="phase__meta"><span class="phase__id">{e(p["id"])}</span> <time>{e(p["period"])}</time></p>
      {badge(p["status"])}
    </header>
    <h3 class="phase__title">{e(p["title"])}</h3>
    <p class="phase__question">{rich(p["question"])}</p>
    <p class="phase__decision"><span class="phase__decision-label">판단</span>{rich(p["decision"])}</p>
    <details class="phase__more"{" open" if p["status"] == "active" else ""}>
      <summary>수행 내용과 결과</summary>
      <dl class="phase__facts">
        <div><dt>수행</dt><dd><ul class="bullets bullets--compact">{did}</ul></dd></div>
        <div><dt>결과</dt><dd>{rich(p["result"])}</dd></div>
      </dl>
    </details>
    <ul class="thumbs" aria-label="{e(p["id"])} 관련 자료">{thumbs}</ul>
  </article>
</li>"""


def stepper() -> str:
    rows = "".join(
        f"""<li class="step step--{e(s["status"])}">
  <span class="step__n" aria-hidden="true">{s["n"]}</span>
  <div class="step__body">
    <div class="step__head"><h3 class="step__title">{s["n"]}단계 · {e(s["title"])}</h3>{badge(s["status"])}</div>
    <p class="step__detail">{rich(s["detail"])}</p>
    {f'<p class="step__date">{e(s["date"])}</p>' if s["date"] else ""}
  </div>
</li>"""
        for s in D["storm_stages"]
    )
    return f'<ol class="stepper">{rows}</ol>'


def depth_chart() -> str:
    c = D["charts"]["depth"]
    groups = []
    for g in c["groups"]:
        bars = "".join(
            f"""<li class="bar{' bar--highlight' if b.get('highlight') else ''}">
  <span class="bar__label">{e(b["label"])}</span>
  <span class="bar__track"><span class="bar__fill" style="--value:{b["value"] / c["max"]:.4f}"></span></span>
  <span class="bar__value">{b["value"]:.3f}</span>
</li>"""
            for b in g["bars"]
        )
        groups.append(f'<div class="bars"><h4 class="bars__title">{e(g["name"])}</h4><ul class="bars__list">{bars}</ul></div>')
    return f"""
<figure class="chart">
  <figcaption><h3 class="chart__title">{e(c["title"])}</h3><p class="chart__caption">{e(c["caption"])}</p></figcaption>
  {''.join(groups)}
  <p class="chart__takeaway">{rich(c["takeaway"])}</p>
</figure>"""


def psnr_chart() -> str:
    c = D["charts"]["psnr"]
    lo, hi = c["min"], c["max"]

    def pos(v: float) -> str:
        return f"{(v - lo) / (hi - lo):.4f}"

    ticks = "".join(f'<span class="dot-axis__tick" style="--pos:{pos(t)}">{t}</span>' for t in range(lo, hi + 1, 4))
    rows = "".join(
        f"""<li class="dot-row">
  <span class="dot-row__label">{e(r["name"])}</span>
  <span class="dot-row__track" role="img" aria-label="{e(r["name"])}: pretrained {r["before"]} dB, fine-tuned {r["after"]} dB, copy baseline {r["baseline"]} dB">
    <span class="dot-row__span" style="--from:{pos(r["before"])};--to:{pos(r["after"])}"></span>
    <span class="dot-row__baseline" style="--pos:{pos(r["baseline"])}"></span>
    <span class="dot dot--before" style="--pos:{pos(r["before"])}"></span>
    <span class="dot dot--after" style="--pos:{pos(r["after"])}"></span>
  </span>
  <span class="dot-row__value">{r["after"]:.1f}<span class="dot-row__base"> / {r["baseline"]:.1f}</span></span>
</li>"""
        for r in c["rows"]
    )
    return f"""
<figure class="chart">
  <figcaption><h3 class="chart__title">{e(c["title"])}</h3><p class="chart__caption">{e(c["caption"])}</p></figcaption>
  <ul class="legend" aria-label="범례">
    <li><span class="dot dot--before dot--static" aria-hidden="true"></span>pretrained</li>
    <li><span class="dot dot--after dot--static" aria-hidden="true"></span>fine-tuned (f2)</li>
    <li><span class="legend__baseline" aria-hidden="true"></span>copy baseline</li>
  </ul>
  <ul class="dot-rows">{rows}</ul>
  <div class="dot-axis" aria-hidden="true"><span class="dot-row__label"></span><span class="dot-axis__track">{ticks}</span><span class="dot-row__value"></span></div>
  <p class="chart__takeaway">{rich(c["takeaway"])}</p>
</figure>"""


def chips(items: list[tuple[str, str]], name: str, label: str) -> str:
    btns = "".join(
        f'<button type="button" class="chip" data-filter="{e(v)}" aria-pressed="{"true" if v == "all" else "false"}">{e(t)}</button>'
        for v, t in items
    )
    return f'<div class="chips" role="group" aria-label="{e(label)}" data-filter-group="{e(name)}">{btns}</div>'


def media_section() -> str:
    items = [("all", "전체")] + [(p["id"], f'{p["id"]} {p["title"]}') for p in D["phases"]]
    groups = []
    for p in D["phases"]:
        cards = "".join(media_card(m) for m in D["media"] if m["phase"] == p["id"])
        groups.append(
            f'<section class="media-group" data-phase="{e(p["id"])}" aria-labelledby="mg-{e(p["id"])}">'
            f'<h3 class="media-group__title" id="mg-{e(p["id"])}"><span>{e(p["id"])}</span>{e(p["title"])}</h3>'
            f'<div class="media-grid">{cards}</div></section>'
        )
    return (
        chips(items, "media", "단계로 거르기")
        + '<p class="filter-status" aria-live="polite" data-filter-status="media"></p>'
        + f'<div class="media-groups" data-filter-target="media">{"".join(groups)}</div>'
    )


def datasets_section() -> str:
    rows = "".join(
        f"""<li class="row">
  <div class="row__main">
    <h3 class="row__title">{e(d["name"])}</h3>
    <p class="row__meta">{e(d["kind"])} · {e(d["cameras"])} · {e(d["truth"])}</p>
    <p class="row__desc">{rich(d["use"])}</p>
  </div>
  <div class="row__side">{badge(d["status"], d["status_label"])}</div>
</li>"""
        for d in D["datasets"]
    )
    return f'<ul class="rows">{rows}</ul>'


def next_section() -> str:
    tasks = "".join(
        f'<li class="task"><span class="task__n" aria-hidden="true">{i}</span><div><h3 class="task__title">{e(t["title"])}</h3><p class="task__detail">{rich(t["detail"])}</p></div></li>'
        for i, t in enumerate(D["next"], 1)
    )
    risks = "".join(f"<li>{rich(r)}</li>" for r in D["risks"])
    return f"""
<div class="two-col">
  <div class="panel"><h3 class="panel__title">다음 작업</h3><ol class="tasks">{tasks}</ol></div>
  <div class="panel panel--muted"><h3 class="panel__title">위험 요소</h3><ul class="bullets">{risks}</ul></div>
</div>"""


def refs_section() -> str:
    cats = {c["id"]: c["label"] for c in R["categories"]}
    present = [c for c in R["categories"] if any(i["category"] == c["id"] for i in R["items"])]
    items = [("all", "전체"), ("used", "이 연구에서 사용")] + [(c["id"], c["label"]) for c in present]
    rows = []
    for r in sorted(R["items"], key=lambda x: (x["used"] is None, -int(str(x["year"])[:4]))):
        code = f'<a class="ref__link" href="{e(r["code"])}" rel="noopener">코드<span class="visually-hidden">: {e(r["title"])}</span></a>' if r.get("code") else ""
        used = f'<span class="badge badge--active">사용 · {e(r["used"])}</span>' if r.get("used") else ""
        rows.append(
            f"""<li class="ref" data-category="{e(r["category"])}" data-used="{"true" if r.get("used") else "false"}">
  <div class="ref__main">
    <p class="ref__meta"><span>{e(cats[r["category"]])}</span><span>{e(r["venue"])} {e(r["year"])}</span></p>
    <h3 class="ref__title"><a href="{e(r["url"])}" rel="noopener">{e(r["title"])}</a></h3>
    <p class="ref__authors">{e(r["authors"])}</p>
    <p class="ref__desc">{rich(r["relevance"])}</p>
  </div>
  <div class="ref__side">{used}{code}</div>
</li>"""
        )
    return (
        '<div class="toolbar"><label class="search"><span class="visually-hidden">레퍼런스 검색</span>'
        '<input type="search" class="search__input" placeholder="제목·저자·설명 검색 (예: fisheye)" data-search="refs" autocomplete="off"></label></div>'
        + chips(items, "refs", "분류로 거르기")
        + '<p class="filter-status" aria-live="polite" data-filter-status="refs"></p>'
        + f'<ul class="refs" data-filter-target="refs">{"".join(rows)}</ul>'
        + f'<p class="section__note">수집 {e(R["collected"])} · {e(R["method"])} · {len(R["items"])}건</p>'
    )


def paper_section() -> str:
    pp = D["paper"]
    f = pp["figure"]
    pins = "".join(
        f'<button type="button" class="pin" style="--x:{m["x"]}%;--y:{m["y"]}%" data-pin="{m["n"]}" aria-pressed="false" aria-label="{m["n"]}번: {e(m["title"])}">{m["n"]}</button>'
        for m in pp["markers"]
    )
    items = "".join(
        f"""<li class="pin-item" data-pin-item="{m["n"]}">
  <button type="button" class="pin-item__btn" data-pin="{m["n"]}" aria-pressed="false"><span class="pin-item__n" aria-hidden="true">{m["n"]}</span>{e(m["title"])}</button>
  <dl class="pin-item__body"><div><dt>원본</dt><dd>{rich(m["orig"])}</dd></div><div><dt>이 연구</dt><dd>{rich(m["ours"])}</dd></div></dl>
</li>"""
        for m in pp["markers"]
    )
    eqs = "".join(
        f'<li class="eq"><p class="eq__label">{e(q["label"])}</p>{tex(q["tex"])}<p class="eq__note">{rich(q["note"])}</p></li>'
        for q in pp["equations"]
    )
    return f"""
<div class="paper" data-paper>
  <figure class="paper__figure">
    <div class="paper__canvas">
      <img src="{e(f["src"])}" width="{f["w"]}" height="{f["h"]}" alt="{e(f["alt"])}" loading="lazy" decoding="async">
      {pins}
    </div>
    <figcaption class="figure__caption">출처: <a href="{e(f["url"])}" rel="noopener">{e(f["cite"])}</a>. 번호는 이 페이지에서 붙임.</figcaption>
  </figure>
  <ol class="pin-list">{items}</ol>
</div>
<h3 class="subhead">관련 수식</h3>
<ul class="eqs">{eqs}</ul>"""


def explorer() -> str:
    sc = X["scenes"]
    ck = X["checkpoints"]
    scene_btns = "".join(
        f'<button type="button" class="seg__item" data-ex-scene="{e(s["id"])}" aria-pressed="{"true" if s["id"] == "blender06" else "false"}">{e(s["label"])}<span><span class="visually-hidden">, </span>{e(s["note"])}</span></button>'
        for s in sc
    )
    ck_btns = "".join(
        f'<button type="button" class="seg__item seg__item--sm" data-ex-ck="{e(c["id"])}" aria-pressed="{"true" if c["id"] == "f2" else "false"}">{e(c["label"])}</button>'
        for c in ck
    )
    first = X["runs"]["blender06:f2"]
    return f"""
<div class="explorer" data-explorer>
  <script type="application/json" data-explorer-data>{json.dumps(X, ensure_ascii=False)}</script>
  <div class="explorer__controls">
    <div class="seg" role="group" aria-label="장면">{scene_btns}</div>
    <div class="seg seg--wrap" role="group" aria-label="체크포인트">{ck_btns}</div>
  </div>
  <div class="explorer__body">
    <figure class="explorer__figure">
      <ol class="col-heads" aria-hidden="true" data-ex-cols><li>입력 영상</li><li>render</li><li>render depth</li><li>GT depth</li></ol>
      <button type="button" class="zoom" data-zoom aria-label="결과 그림 크게 보기">
        <img class="media-frame" src="{e(first["img"])}" width="{first["w"]}" height="{first["h"]}" alt="선택한 장면과 체크포인트의 결과 격자" data-ex-img>
      </button>
      <figcaption class="figure__caption">행: 카메라 4대. 그림은 eval clip 1개, 숫자는 12개 중앙값.</figcaption>
    </figure>
    <p class="visually-hidden" aria-live="polite" data-ex-live></p>
    <div class="explorer__stats" data-ex-stats></div>
  </div>
</div>"""


def research_page() -> str:
    m, s = D["meta"], D["status"]
    hero = f"""
<section class="hero" id="top" aria-labelledby="hero-title">
  <div class="container hero__grid">
    <div class="hero__text">
      <p class="eyebrow">연구 현황 · 연구자용</p>
      <h1 class="hero__title" id="hero-title">{e(m["title"])}</h1>
      <p class="hero__lead">{rich(m["subtitle"])}</p>
    </div>
    <div class="status-card">
      <div class="status-card__head">{badge("active", s["label"])}<p class="status-card__phase">{e(s["phase"])}</p></div>
      <p class="status-card__step"><strong>{s["step"]}</strong> / {s["steps"]}단계</p>
      {progress_bar(D["storm_stages"])}
      <p class="status-card__summary">{rich(s["summary"])}</p>
      <a class="button" href="#current">단계별 현황</a>
    </div>
  </div>
  <div class="container">
    <h2 class="visually-hidden">핵심 지표</h2>
    <ul class="kpis">{"".join(kpi_card(k, {"done": "개선", "risk": "baseline 미달", "hold": "측정 범위 다름"}) for k in D["kpis"])}</ul>
    <p class="section__note">평가 조건이 다른 값은 카드 아래에 적었다.</p>
  </div>
</section>"""
    p = D["problem"]
    pm = p["media"][0]
    problem = section(
        "problem", "문제 정의", p["title"],
        f"""<div class="split">
  <figure class="figure">{video_tag(pm["src"], pm["poster"], pm["alt"])}
    <figcaption class="figure__caption">{rich(pm["caption"])} <span class="figure__source">출처: {e(pm["source"])}</span></figcaption></figure>
  <div class="prose"><p class="lead">{rich(p["lead"])}</p>{tex(p["tex"])}<ul class="bullets">{"".join(f"<li>{rich(x)}</li>" for x in p["points"])}</ul></div>
</div>""",
    )
    structure = section("structure", "구조도", D["diagram"]["title"], diagram(D["diagram"]), lead=D["diagram"]["lead"], subtle=True)
    paper = section("paper", "논문 그림", D["paper"]["title"], paper_section(), lead=D["paper"]["lead"])
    phases = section("phases", "진행 경과", D["phases_title"], f'<ol class="timeline">{"".join(phase_item(x) for x in D["phases"])}</ol>', lead=D["phases_lead"], subtle=True)
    current = section(
        "current", "현재 단계 · P4", D["current_title"],
        f'<div class="current-grid">{stepper()}<div class="charts">{depth_chart()}{psnr_chart()}</div></div>',
        lead=D["current_lead"],
    )
    exp = section(
        "explorer", "결과 비교기", "장면과 체크포인트를 골라 결과를 비교",
        explorer(),
        subtle=True,
        lead="버튼을 누르면 그림과 지표가 바로 바뀐다. 시야각(θ) 구간별 수치로 어안 가장자리 성능을 따로 볼 수 있다. 없는 조합(실제 주차장의 GT depth 등)은 버튼이 꺼진다.",
    )
    media = section("media", "결과 자료", "단계별 결과 영상과 그림", media_section(), lead="영상은 화면에 들어오면 소리 없이 반복 재생한다. 움직임 줄이기 설정을 켜 두면 자동 재생하지 않는다.")
    data = section("data", "데이터", "사용 데이터와 다음 작업", datasets_section() + next_section(), subtle=True)
    refs = section("refs", "레퍼런스", "관련 연구와 데이터셋", refs_section())
    body = hero + problem + structure + paper + phases + current + exp + media + data + refs
    return shell("research", f'{m["title"]} · 연구자용', m["subtitle"], body)


def main() -> None:
    for name, html in (("index.html", general_page()), ("research.html", research_page())):
        assert "{{" not in html and "**" not in html, name
        (ROOT / name).write_text(html, encoding="utf-8")
        print(name, len(html), "bytes")


if __name__ == "__main__":
    main()
