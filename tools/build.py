#!/usr/bin/env python3
"""data/*.json -> index.html(일반용), research.html(연구자용)

표준 라이브러리만 사용. 실행: python3 tools/build.py
문구 안의 **굵게**는 <strong>으로 변환.
"""
from __future__ import annotations

import json
import re
import struct
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_DIM_CACHE: dict[str, tuple[int, int] | None] = {}


def img_dims(rel_src: str) -> tuple[int, int] | None:
    """표준 라이브러리만으로 PNG/JPEG 크기를 읽음."""
    if rel_src in _DIM_CACHE:
        return _DIM_CACHE[rel_src]
    p = ROOT / rel_src
    if not p.is_file():
        _DIM_CACHE[rel_src] = None
        return None
    data = p.read_bytes()
    dims = None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        w, h = struct.unpack(">II", data[16:24])
        dims = (w, h)
    elif data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i + 9 < n:
            if data[i] != 0xFF:
                break
            marker = data[i + 1]
            while marker == 0xFF and i + 2 < n:
                i += 1
                marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                dims = (w, h)
                break
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
            else:
                seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
                i += 2 + seg_len
    _DIM_CACHE[rel_src] = dims
    return dims


def img_attrs(rel_src: str) -> str:
    dims = img_dims(rel_src)
    return f' width="{dims[0]}" height="{dims[1]}"' if dims else ""


def load(name: str) -> dict:
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


D = load("dashboard.json")   # 연구자용
G = load("general.json")     # 일반용
R = load("references.json")
X = load("explorer.json")    # 같은 순간 비교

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
    """escape 후 **x**를 <strong>x</strong>로 변환."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s))


def tex(src: str, display: bool = True) -> str:
    """KaTeX 수식 자리. JS가 없으면 LaTeX 원문 표시."""
    tag = "div" if display else "span"
    return f'<{tag} class="math{" math--block" if display else ""}" data-tex="{e(src)}" data-display="{str(display).lower()}">{e(src)}</{tag}>'


def badge(status: str, label: str | None = None) -> str:
    return f'<span class="badge badge--{e(status)}">{e(label or STATUS_LABEL[status])}</span>'


# ====================================================================== shell
NAV = {
    "general": [("results", "결과"), ("limits", "남은 문제"), ("how", "만드는 순서"), ("problem", "기존 화면"), ("journey", "지나온 길")],
    "research": [("results", "결과"), ("limits", "남은 문제"), ("synth", "정답과 비교"), ("structure", "구조도"), ("problem", "기존 화면"), ("phases", "진행 경과"), ("data-refs", "데이터 · 레퍼런스")],
}


def shell(audience: str, title: str, description: str, body: str) -> str:
    nav = "".join(f'<li><a href="#{k}">{e(v)}</a></li>' for k, v in NAV[audience])
    up = e(D["meta"]["updated"])
    if audience == "general":
        footer = (
            f'<p>기준일 <time datetime="{up}">{up}</time></p>'
            '<p>실제 주차장 그림·영상은 AVM-SLAM 공개 데이터셋 (Li et al., IROS 2024)으로 만듦.</p>'
            '<p>방법과 수치 상세: <a href="research.html">연구자용 페이지</a></p>'
        )
    else:
        footer = (
            f'<p>기준일 <time datetime="{up}">{up}</time></p>'
            '<p>실제 주차장 그림·영상은 AVM-SLAM 공개 데이터셋 (Li et al., IROS 2024), 합성 장면은 자체 제작한 주차장으로 만듦.</p>'
            f'<p><a href="{e(D["meta"]["repo"])}" rel="noopener">GitHub 저장소</a></p>'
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
    <div class="drawer__head"><h2 class="drawer__title" id="drawer-title">Figure</h2><button type="button" class="drawer__close" data-drawer-close>닫기</button></div>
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
            f'<img class="media-frame" src="{e(m["src"])}"{img_attrs(m["src"])} alt="{e(m["alt"])}" loading="lazy" decoding="async"></a>'
        )
    if m["kind"] == "pair":
        cells = "".join(
            f'<figure class="pair__cell"><img class="media-frame" src="{e(i["src"])}"{img_attrs(i["src"])} alt="{e(i["alt"])}" '
            f'loading="lazy" decoding="async"><figcaption class="pair__label">{e(i["label"])}</figcaption></figure>'
            for i in m["items"]
        )
        ratio = f' style="--pair-ratio:{e(m["ratio"])}"' if m.get("ratio") else ""
        return f'<div class="pair"{ratio}>{cells}</div>'
    if m["kind"] == "compare_panel":
        sid = f'cmp-{e(m["id"])}'
        slider = compare_slider(m["before"], m["after"], sid)
        a = m["aside"]
        return (
            f'<div class="compare-panel"><div class="compare-panel__aside">'
            f'<p class="compare-panel__label">{e(a["label"])}</p>'
            f'<a class="media-link" href="{e(a["src"])}" aria-label="{e(a["label"])}: 원본 크기로 열기">'
            f'<img class="media-frame" src="{e(a["src"])}"{img_attrs(a["src"])} alt="{e(a["alt"])}" loading="lazy" decoding="async"></a>'
            f'</div><div class="compare-panel__main"><p class="compare-panel__label">{e(m["slider_label"])}</p>{slider}</div></div>'
        )
    if m["kind"] == "slider_grid":
        cells = "".join(
            f'<div class="quad-zoom__item"><div class="quad-zoom__head"><span>{e(i["name"])}</span>'
            f'<span class="quad-zoom__verdict{" quad-zoom__verdict--warn" if i.get("warn") else ""}">{e(i["verdict"])}</span></div>'
            + compare_slider(
                {"src": i["before"], "label": m["before_label"], "alt": i["alt_before"]},
                {"src": i["after"], "label": m["after_label"], "alt": i["alt_after"]},
                f'cmp-{m["id"]}-{i["id"]}', f'{i["name"]} 카메라: 사진과 판정의 경계 위치',
            )
            + "</div>"
            for i in m["items"]
        )
        return f'<div class="quad-zoom">{cells}</div>'
    if m["kind"] == "quad_zoom":
        cards = []
        for idx, p in enumerate(m["panels"], 1):
            warn = " quad-zoom__verdict--warn" if p.get("warn") else ""
            cards.append(
                f'<div class="quad-zoom__item">'
                f'<div class="quad-zoom__head"><span>{idx}. {e(p["title"])}</span><span class="quad-zoom__verdict{warn}">{e(p["verdict"])}</span></div>'
                f'<div class="quad-zoom__imgs">'
                f'<figure><a class="media-link" href="{e(p["full"])}" aria-label="{e(p["title"])} 전체: 원본 크기로 열기"><img class="media-frame" src="{e(p["full"])}"{img_attrs(p["full"])} alt="{e(p["alt_full"])}" loading="lazy" decoding="async"></a><figcaption class="quad-zoom__sub">전체 (점선 = 확대 구역)</figcaption></figure>'
                f'<figure><a class="media-link" href="{e(p["zoom"])}" aria-label="{e(p["title"])} 확대: 원본 크기로 열기"><img class="media-frame" src="{e(p["zoom"])}"{img_attrs(p["zoom"])} alt="{e(p["alt_zoom"])}" loading="lazy" decoding="async"></a><figcaption class="quad-zoom__sub">점선 구역 확대</figcaption></figure>'
                f'</div></div>'
            )
        return f'<div class="quad-zoom">{"".join(cards)}</div>'
    raise ValueError(m["kind"])


def media_card(m: dict, phase_label: str = "") -> str:
    wide = " media-card--wide" if m.get("wide") else " media-card--side" if m.get("side") else ""
    mid = f' id="m-{e(m["id"])}"' if m.get("id") else ""
    phase = f'<p class="media-card__phase">{e(phase_label)}</p>' if phase_label else ""
    src_html = f'<p class="media-card__source">출처: {e(m["source"])}</p>' if m.get("source") else ""
    return f"""
<article class="media-card{wide}"{mid}>
  <div class="media-card__visual">{media_body(m)}</div>
  <div class="media-card__text">
    {phase}
    <h3 class="media-card__title">{e(m["title"])}</h3>
    <p class="media-card__caption">{rich(m["caption"])}</p>
    {src_html}
  </div>
</article>"""


def diagram(dg: dict) -> str:
    rows = []
    for r in dg["rows"]:
        nodes = []
        for i, n in enumerate(r["nodes"]):
            mark = n.get("mark", "")
            lines = "".join(f"<li>{rich(x)}</li>" for x in n.get("lines", []))
            if i:
                nodes.append('<li class="flow__arrow" aria-hidden="true"></li>')
            nodes.append(
                f"""<li class="node{' node--' + mark if mark else ''}">
  <p class="node__tag">{e(n["tag"])}</p>
  <h4 class="node__title">{rich(n["title"])}</h4>
  <ul class="node__lines">{lines}</ul>
</li>"""
            )
        rows.append(f'<div class="flow"><h3 class="flow__label">{e(r["label"])}</h3><ol class="flow__nodes">{"".join(nodes)}</ol></div>')
    legend = ""
    if any(n.get("mark") == "changed" for r in dg["rows"] for n in r["nodes"]):
        legend = (
            '<ul class="legend legend--diagram" aria-label="구조도 범례">'
            '<li><span class="legend__box legend__box--changed" aria-hidden="true"></span>바꾼 부분</li>'
            '</ul>'
        )
    return f'<figure class="diagram">{legend}{"".join(rows)}</figure>'


def explain(title: str, body: str) -> str:
    return f'<aside class="explain" aria-label="{e(title)}"><p class="explain__title">{e(title)}</p><div class="explain__body">{body}</div></aside>'


def hero(audience: str, title: str, lead: str, status: dict, video: dict) -> str:
    return f"""
<section class="hero" id="top" aria-labelledby="hero-title">
  <div class="container hero__grid">
    <div class="hero__text">
      <p class="eyebrow">연구 현황 · {e(audience)}</p>
      <h1 class="hero__title" id="hero-title">{e(title)}</h1>
      <p class="hero__lead">{rich(lead)}</p>
      <p class="hero__now">{badge("active", status["label"])}<span>{rich(status["now"])}</span></p>
      <a class="button" href="#results">결과 보기</a>
    </div>
    <figure class="figure hero__figure">
      {video_tag(video["src"], video["poster"], video["alt"])}
      <figcaption class="figure__caption"><strong>{e(video["title"])}</strong> {rich(video["caption"])} <span class="figure__source">출처: {e(video["source"])}</span></figcaption>
    </figure>
  </div>
</section>"""


def visual_steps(steps: list[dict]) -> str:
    """입력부터 top view까지 같은 순간의 실제 그림으로 보여 주는 순서도."""
    items = "".join(
        f"""<li class="vstep">
  <a class="media-link" href="{e(s["src"])}" aria-label="{e(s["title"])}: 원본 크기로 열기"><img class="media-frame" src="{e(s["src"])}"{img_attrs(s["src"])} alt="{e(s["alt"])}" loading="lazy" decoding="async"></a>
  <h3 class="vstep__title"><span class="vstep__n" aria-hidden="true">{i}</span>{e(s["title"])}</h3>
  <p class="vstep__text">{rich(s["text"])}</p>
</li>"""
        for i, s in enumerate(steps, 1)
    )
    return f'<ol class="vsteps">{items}</ol>'


def task_panel(tasks: list[dict], note: str) -> str:
    items = "".join(
        f'<li class="task"><span class="task__n" aria-hidden="true">{i}</span><div><h4 class="task__title">{e(t["title"])}</h4><p class="task__detail">{rich(t["detail"])}</p></div></li>'
        for i, t in enumerate(tasks, 1)
    )
    return f'<div class="panel panel--next"><h3 class="panel__title">다음 할 일</h3><ol class="tasks">{items}</ol><p class="section__note">{rich(note)}</p></div>'


# ====================================================================== general page
def stretch_calculator() -> str:
    """AVM 늘어짐 계산기. d' = d·H/(H−h)."""
    return """
<div class="calc" data-calc>
  <div class="calc__controls">
    <div class="field">
      <label for="calc-h">물체 높이 <output class="field__value" for="calc-h" data-out="h">0.50 m</output></label>
      <input id="calc-h" type="range" min="0" max="1.2" step="0.05" value="0.5" data-in="h">
      <p class="field__hint">0 m는 바닥 표시, 0.5 m는 차 문 아래쪽 높이임.</p>
    </div>
    <div class="field">
      <label for="calc-H">카메라 높이 <output class="field__value" for="calc-H" data-out="H">1.00 m</output></label>
      <input id="calc-H" type="range" min="0.6" max="1.4" step="0.05" value="1.0" data-in="H">
      <p class="field__hint">주차장 차량은 차체 높이에 fisheye 카메라가 달림.</p>
    </div>
    <div class="field">
      <label for="calc-d">실제 거리 <output class="field__value" for="calc-d" data-out="d">2.0 m</output></label>
      <input id="calc-d" type="range" min="0.5" max="5" step="0.1" value="2" data-in="d">
    </div>
  </div>
  <div class="calc__result">
    <svg class="calc__svg" viewBox="0 0 520 220" role="img" aria-labelledby="calc-svg-title" data-svg>
      <title id="calc-svg-title">옆에서 본 그림: 카메라에서 물체의 한 점을 지나는 선이 바닥에 닿는 위치</title>
      <line class="calc__ground" x1="10" y1="190" x2="510" y2="190"/>
      <line class="calc__pole" data-el="pole" x1="40" y1="190" x2="40" y2="90"/>
      <circle class="calc__cam" data-el="cam" cx="40" cy="90" r="7"/>
      <line class="calc__ray" data-el="ray" x1="40" y1="90" x2="300" y2="190"/>
      <line class="calc__obj" data-el="obj" x1="160" y1="190" x2="160" y2="150"/>
      <circle class="calc__pt" data-el="pt" cx="160" cy="150" r="5"/>
      <line class="calc__stretch" data-el="stretch" x1="160" y1="196" x2="300" y2="196"/>
      <text class="calc__label" data-el="labelReal" x="160" y="212">실제 위치</text>
      <text class="calc__label calc__label--accent" data-el="labelAvm" x="300" y="212">기존 화면에 그려지는 곳</text>
    </svg>
    <p class="calc__readout" aria-live="polite" data-readout></p>
  </div>
</div>"""


def compare_slider(before: dict, after: dict, slider_id: str = "compare-range", label: str = "두 화면 경계 위치") -> str:
    return f"""
<div class="compare" data-compare style="--pos:50%">
  <img class="compare__img" src="{e(before["src"])}"{img_attrs(before["src"])} alt="{e(before["alt"])}" loading="lazy" decoding="async">
  <div class="compare__top"><img class="compare__img" src="{e(after["src"])}"{img_attrs(after["src"])} alt="{e(after["alt"])}" loading="lazy" decoding="async"></div>
  <span class="compare__tag compare__tag--start">{e(before["label"])}</span>
  <span class="compare__tag compare__tag--end">{e(after["label"])}</span>
  <span class="compare__handle" aria-hidden="true"></span>
  <input id="{e(slider_id)}" aria-label="{e(label)}" class="compare__range" type="range" min="0" max="100" value="50" data-compare-range>
</div>"""


def general_page() -> str:
    g = G
    top = hero("일반용", g["meta"]["title"], g["meta"]["lead"], g["status"], g["hero"])
    results = section("results", "결과", g["results_title"], f'<div class="media-stack">{"".join(media_card(x) for x in g["media"])}</div>', subtle=True)
    limits = section(
        "limits", "남은 문제", g["limits_title"],
        f'<div class="limit-grid">{"".join(media_card(x) for x in g["limits"])}{task_panel(g["next"], g["limits_note"])}</div>',
    )
    how = section(
        "how", "만드는 순서", "영상 4장에서 top view까지",
        visual_steps(g["steps"])
        + explain(
            "3D를 먼저 만드는 이유",
            "<p>주차 화면은 차와 벽까지의 <strong>거리 정확도</strong>가 중요함. 3D 모양을 먼저 만들면 위에서 내려다봐도 거리가 유지됨.</p>",
        ),
        subtle=True,
    )

    p = g["problem"]
    m = p["media"]
    problem_visual = (
        f'<a class="media-link" href="{e(m["src"])}" aria-label="{e(m["label"])}: 원본 크기로 열기">'
        f'<img class="media-frame" src="{e(m["src"])}"{img_attrs(m["src"])} alt="{e(m["alt"])}" loading="lazy" decoding="async"></a>'
    )
    problem = section(
        "problem", "기존 화면", p["title"],
        f"""<div class="split">
  <figure class="figure">{problem_visual}
    <figcaption class="figure__caption">{rich(m["caption"])} <span class="figure__source">출처: {e(m["source"])}</span></figcaption></figure>
  <div class="prose"><p class="lead">{rich(p["lead"])}</p><ul class="bullets">{"".join(f"<li>{rich(x)}</li>" for x in p["points"])}</ul></div>
</div>
<h3 class="subhead" id="try">물체 높이에 따른 늘어짐 계산</h3>"""
        + stretch_calculator()
        + explain(
            "계산식",
            "<p>기존 화면은 물체의 한 점을 아래 거리의 바닥에 그림.</p>"
            + tex("\\text{그려지는 거리} = \\text{실제 거리} \\times \\frac{\\text{카메라 높이}}{\\text{카메라 높이} - \\text{점의 높이}}")
            + "<p>점의 높이가 카메라 높이에 가까워질수록 분모가 0에 가까워져 그려지는 거리가 끝없이 멀어짐. 카메라보다 높은 부분은 바닥에 그려지지 않음.</p>",
        ),
    )

    journey_items = "".join(
        f"""<li class="journey__item journey__item--{e(j["status"])}">
  <div class="journey__head"><span class="journey__period">{e(j["period"])}</span>{badge(j["status"])}</div>
  <h3 class="journey__title">{e(j["title"])}</h3>
  <p class="journey__text">{rich(j["text"])}</p>
</li>"""
        for j in g["journey"]
    )
    journey = section("journey", "지나온 길", "거쳐 온 방법", f'<ol class="journey">{journey_items}</ol>', subtle=True)
    gl = "".join(
        f'<div class="gloss__item" id="g-{i}"><dt>{e(x["term"])}</dt><dd>{rich(x["def"])}</dd></div>'
        for i, x in enumerate(g["glossary"])
    )
    glossary = section("glossary", "용어", "용어 풀이", f'<dl class="gloss" id="glossary-list">{gl}</dl>')
    body = top + results + limits + how + problem + journey + glossary
    return shell("general", f'{g["meta"]["title"]} · 연구 현황', g["meta"]["lead"], body)


# ====================================================================== research page
MEDIA = {m["id"]: m for m in D["media"]}


def phase_item(p: dict) -> str:
    if p.get("compact"):
        return f"""
<li class="phase phase--{e(p["status"])} phase--compact" id="phase-{e(p["id"])}">
  <div class="phase__rail" aria-hidden="true"><span class="phase__dot"></span></div>
  <article class="phase__card">
    <header class="phase__head">
      <p class="phase__meta"><span class="phase__id">{e(p["id"])}</span> <time>{e(p["period"])}</time></p>
      {badge(p["status"])}
    </header>
    <h3 class="phase__title">{e(p["title"])}</h3>
    <p class="phase__summary">{rich(p["summary"])}</p>
  </article>
</li>"""

    did = "".join(f"<li>{rich(x)}</li>" for x in p["did"])

    def thumb_src(m):
        if m.get("poster"):
            return m["poster"]
        if m.get("src"):
            return m["src"]
        if m.get("after"):
            return m["after"]["src"]
        if m.get("panels"):
            return m["panels"][0]["full"]
        return m["items"][1].get("src") or m["items"][1]["after"]

    thumbs = "".join(
        f'<li><a class="thumb" href="#m-{e(mid)}" data-drawer="m-{e(mid)}" data-drawer-title="{e(p["id"])} · {e(MEDIA[mid]["title"])}"><img src="{e(thumb_src(MEDIA[mid]))}"{img_attrs(thumb_src(MEDIA[mid]))} alt="" loading="lazy" decoding="async"><span>{e(MEDIA[mid]["title"])}</span></a></li>'
        for mid in p.get("media", [])
    )
    thumbs_html = f'<ul class="thumbs" aria-label="{e(p["id"])} 관련 자료">{thumbs}</ul>' if thumbs else ""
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
    {thumbs_html}
  </article>
</li>"""


def chips(items: list[tuple[str, str]], name: str, label: str) -> str:
    btns = "".join(
        f'<button type="button" class="chip" data-filter="{e(v)}" aria-pressed="{"true" if v == "all" else "false"}">{e(t)}</button>'
        for v, t in items
    )
    return f'<div class="chips" role="group" aria-label="{e(label)}" data-filter-group="{e(name)}">{btns}</div>'


def datasets_section() -> str:
    rows = []
    for d in D["datasets"]:
        meta_parts = [x for x in (d["kind"], d["cameras"], d["truth"]) if x]
        meta = " · ".join(e(x) for x in meta_parts)
        rows.append(
            f"""<li class="row">
  <div class="row__main">
    <h3 class="row__title">{e(d["name"])}</h3>
    <p class="row__meta">{meta}</p>
    <p class="row__desc">{rich(d["use"])}</p>
  </div>
  <div class="row__side">{badge(d["status"], d["status_label"])}</div>
</li>"""
        )
    return f'<ul class="rows">{"".join(rows)}</ul>'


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
        '<input type="search" class="search__input" placeholder="제목·저자·학회·설명 검색" data-search="refs" autocomplete="off"></label></div>'
        + chips(items, "refs", "분류로 거르기")
        + '<p class="filter-status" aria-live="polite" data-filter-status="refs"></p>'
        + f'<ul class="refs" data-filter-target="refs" data-page-size="10">{"".join(rows)}</ul>'
        + '<nav class="pagination" aria-label="레퍼런스 페이지" data-pagination="refs" hidden></nav>'
        + f'<p class="section__note">수집 {e(R["collected"])} · 총 {len(R["items"])}건</p>'
    )


def data_refs_section() -> str:
    return (
        '<div data-tabs>'
        '<div class="tabs" role="tablist" aria-label="데이터와 레퍼런스">'
        '<button type="button" class="tab" role="tab" id="tab-data" aria-controls="panel-data" aria-selected="true">데이터</button>'
        f'<button type="button" class="tab" role="tab" id="tab-refs" aria-controls="panel-refs" aria-selected="false">레퍼런스 ({len(R["items"])})</button>'
        '</div>'
        f'<div class="tab-panel" role="tabpanel" id="panel-data" aria-labelledby="tab-data">{datasets_section()}</div>'
        f'<div class="tab-panel" role="tabpanel" id="panel-refs" aria-labelledby="tab-refs">{refs_section()}</div>'
        '</div>'
    )


def scene_viewer() -> str:
    """같은 순간의 top view를 방식별로 바꿔 보기."""
    views = X["views"]
    first = next(v for v in views if v["id"] == X["default"])
    a = X["inputs"]
    btns = "".join(
        f'<button type="button" class="seg__item" data-view="{e(v["id"])}" aria-pressed="{"true" if v is first else "false"}">{e(v["label"])}</button>'
        for v in views
    )
    return f"""
<div class="viewer" data-viewer>
  <script type="application/json" data-viewer-data>{json.dumps(X, ensure_ascii=False)}</script>
  <figure class="viewer__main explorer__figure">
    <div class="seg seg--wrap" role="group" aria-label="top view 방식">{btns}</div>
    <button type="button" class="zoom" data-zoom title="크게 보기">
      <img class="media-frame" src="{e(first["src"])}" width="{first["w"]}" height="{first["h"]}" alt="{e(first["alt"])}" data-view-img>
    </button>
    <figcaption class="figure__caption viewer__caption" aria-live="polite" data-view-caption>{e(first["caption"])}</figcaption>
  </figure>
  <div class="viewer__aside">
    <p class="compare-panel__label">{e(a["label"])}</p>
    <a class="media-link" href="{e(a["src"])}" aria-label="{e(a["label"])}: 원본 크기로 열기"><img class="media-frame" src="{e(a["src"])}"{img_attrs(a["src"])} alt="{e(a["alt"])}" loading="lazy" decoding="async"></a>
    <p class="figure__caption">{rich(D["scene"]["note"])} <span class="figure__source">출처: {e(X["source"])}</span></p>
  </div>
</div>"""


def research_page() -> str:
    m = D["meta"]
    top = hero("연구자용", m["title"], m["subtitle"], D["status"], D["hero"])
    cards = lambda *ids: "".join(media_card(MEDIA[k]) for k in ids)
    results = section(
        "results", "결과", D["scene"]["title"],
        scene_viewer() + f'<div class="media-stack media-stack--after">{cards("split", "drive2")}</div>',
        subtle=True,
    )
    limits = section(
        "limits", "남은 문제", D["limits_title"],
        f'<div class="limit-grid">{cards("fix_worse", "merge")}{task_panel(D["next"], D["limits_note"])}</div>',
    )
    synth = section(
        "synth", "정답과 비교", D["synth"]["title"],
        f'<div class="media-stack">{cards("synth_move", "synth_depth")}</div>', lead=D["synth"]["lead"], subtle=True,
    )
    structure = section("structure", "구조도", D["diagram"]["title"], visual_steps(D["steps"]) + diagram(D["diagram"]))

    p = D["problem"]
    pm = p["media"][0]
    pm_visual = (
        f'<a class="media-link" href="{e(pm["src"])}" aria-label="{e(pm["label"])}: 원본 크기로 열기">'
        f'<img class="media-frame" src="{e(pm["src"])}"{img_attrs(pm["src"])} alt="{e(pm["alt"])}" loading="lazy" decoding="async"></a>'
    )
    problem = section(
        "problem", "기존 화면", p["title"],
        f"""<div class="split">
  <figure class="figure">{pm_visual}
    <figcaption class="figure__caption">{rich(pm["caption"])} <span class="figure__source">출처: {e(pm["source"])}</span></figcaption></figure>
  <div class="prose"><p class="lead">{rich(p["lead"])}</p>{tex(p["tex"])}<ul class="bullets">{"".join(f"<li>{rich(x)}</li>" for x in p["points"])}</ul></div>
</div>""",
        subtle=True,
    )
    phases = section("phases", "진행 경과", D["phases_title"], f'<ol class="timeline">{"".join(phase_item(x) for x in D["phases"])}</ol>')
    data_refs = section("data-refs", "데이터 · 레퍼런스", "데이터셋과 관련 연구", data_refs_section(), subtle=True)
    shown = {"split", "drive2", "fix_worse", "merge", "synth_move", "synth_depth"}
    # 진행 경과 썸네일이 여는 이전 단계 그림
    pool = "<div hidden>" + "".join(media_card(x) for x in D["media"] if x["id"] not in shown) + "</div>"
    body = top + results + limits + synth + structure + problem + phases + data_refs + pool
    return shell("research", f'{m["title"]} · 연구자용', m["subtitle"], body)


def main() -> None:
    for name, html in (("index.html", general_page()), ("research.html", research_page())):
        assert "{{" not in html and "**" not in html, name
        (ROOT / name).write_text(html, encoding="utf-8")
        print(name, len(html), "bytes")


if __name__ == "__main__":
    main()
