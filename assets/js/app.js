// app.js — 거르기·검색, 현재 섹션 표시, 보이는 영상만 재생, 늘어짐 계산기, 비교 슬라이더,
// 결과 비교기, 그림 확대. 외부 라이브러리 없음. JS가 없어도 내용은 모두 읽힌다.
(() => {
  "use strict";

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];
  const fmt = (v, d = 1) => (v == null ? "–" : Number(v).toFixed(d));
  const pct = (v) => (v == null ? "–" : `${(v * 100).toFixed(1)} %`);

  // ---------------------------------------------------------- filters + search
  const counters = {
    media: (n) => `단계 ${n}개 표시`,
    refs: (n) => `레퍼런스 ${n}건 표시`,
  };

  for (const group of $$("[data-filter-group]")) {
    const name = group.dataset.filterGroup;
    const target = $(`[data-filter-target="${name}"]`);
    const status = $(`[data-filter-status="${name}"]`);
    const search = $(`[data-search="${name}"]`);
    const items = [...target.children];
    let filter = "all";

    const empty = document.createElement("div");
    empty.className = "empty";
    empty.hidden = true;
    empty.innerHTML =
      '<p class="empty__title">조건에 맞는 항목 없음</p><p class="empty__body"></p><button type="button" class="chip" aria-pressed="false">조건 지우기</button>';
    target.after(empty);
    empty.querySelector("button").addEventListener("click", () => {
      if (search) search.value = "";
      select(group.querySelector('[data-filter="all"]'));
    });

    const apply = () => {
      const q = (search?.value || "").trim().toLowerCase();
      let shown = 0;
      for (const el of items) {
        const byFilter =
          filter === "all" ||
          el.dataset.phase === filter ||
          el.dataset.category === filter ||
          (filter === "used" && el.dataset.used === "true");
        const byText = !q || el.textContent.toLowerCase().includes(q);
        const match = byFilter && byText;
        el.hidden = !match;
        if (match) shown += 1;
        else $$("video", el).forEach((v) => v.pause());
      }
      status.textContent = counters[name](shown);
      empty.hidden = shown > 0;
      if (!shown) {
        const label = group.querySelector('[aria-pressed="true"]')?.textContent || "";
        empty.querySelector(".empty__body").textContent = q ? `검색어 “${q}”, 분류 “${label}”` : `분류 “${label}”`;
      }
    };

    const select = (chip) => {
      for (const c of $$("[data-filter]", group)) c.setAttribute("aria-pressed", String(c === chip));
      filter = chip.dataset.filter;
      apply();
    };

    group.addEventListener("click", (event) => {
      const chip = event.target.closest("[data-filter]");
      if (chip) select(chip);
    });
    search?.addEventListener("input", apply);
    apply();
  }

  // ---------------------------------------------------------- current section in nav
  const links = new Map($$(".site-nav a").map((a) => [a.getAttribute("href").slice(1), a]));
  const sections = [...links.keys()].map((id) => document.getElementById(id)).filter(Boolean);
  if ("IntersectionObserver" in window && sections.length) {
    const visible = new Set();
    const io = new IntersectionObserver(
      (entries) => {
        for (const en of entries) en.isIntersecting ? visible.add(en.target.id) : visible.delete(en.target.id);
        const current = sections.find((s) => visible.has(s.id));
        for (const [id, a] of links) {
          if (current && id === current.id) {
            a.setAttribute("aria-current", "true");
            const nav = a.closest(".site-nav");
            if (nav && nav.scrollWidth > nav.clientWidth) {
              const left = a.offsetLeft - nav.clientWidth / 2 + a.offsetWidth / 2;
              nav.scrollTo({ left, behavior: reduce.matches ? "auto" : "smooth" });
            }
          } else a.removeAttribute("aria-current");
        }
      },
      { rootMargin: "-40% 0px -55% 0px" }
    );
    sections.forEach((s) => io.observe(s));
  }

  // ---------------------------------------------------------- autoplay only visible videos
  const videos = $$("video[data-autoplay]");
  const userPaused = new WeakSet();
  for (const v of videos) {
    v.addEventListener("pause", () => {
      if (v.dataset.autoPausing !== "1" && !v.ended) userPaused.add(v);
    });
    v.addEventListener("play", () => userPaused.delete(v));
  }
  if ("IntersectionObserver" in window) {
    const vio = new IntersectionObserver(
      (entries) => {
        for (const en of entries) {
          const v = en.target;
          if (en.isIntersecting && !reduce.matches && !userPaused.has(v)) {
            if (v.preload === "none") v.preload = "auto";
            v.play().catch(() => {});
          } else if (!en.isIntersecting && !v.paused) {
            v.dataset.autoPausing = "1";
            v.pause();
            delete v.dataset.autoPausing;
          }
        }
      },
      { threshold: 0.35 }
    );
    videos.forEach((v) => vio.observe(v));
  }

  // ---------------------------------------------------------- stretch calculator: d' = d·H/(H−h)
  const calc = $("[data-calc]");
  if (calc) {
    const inputs = Object.fromEntries($$("[data-in]", calc).map((i) => [i.dataset.in, i]));
    const outs = Object.fromEntries($$("[data-out]", calc).map((o) => [o.dataset.out, o]));
    const el = Object.fromEntries($$("[data-el]", calc).map((n) => [n.dataset.el, n]));
    const readout = $("[data-readout]", calc);
    const set = (node, attrs) => Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, v));

    const draw = () => {
      const h = +inputs.h.value;
      const H = +inputs.H.value;
      const d = +inputs.d.value;
      outs.h.textContent = `${h.toFixed(2)} m`;
      outs.H.textContent = `${H.toFixed(2)} m`;
      outs.d.textContent = `${d.toFixed(1)} m`;

      // 그림 좌표: 바닥 y=190, 1 m = 70 px(가로), 1 m = 80 px(세로). 카메라 x=40.
      const gx = (m) => 40 + m * 70;
      const gy = (m) => 190 - m * 80;
      const camY = gy(H);
      set(el.pole, { y2: camY });
      set(el.cam, { cy: camY });
      set(el.obj, { x1: gx(d), x2: gx(d), y2: gy(h) });
      set(el.pt, { cx: gx(d), cy: gy(h) });

      const reach = h < H - 1e-6;
      const dPrime = reach ? (d * H) / (H - h) : Infinity;
      const xEnd = reach ? Math.min(gx(dPrime), 505) : 505;
      // 광선: 카메라 → 점 → 바닥(또는 화면 끝)
      const t = reach ? 1 : (505 - 40) / (gx(d) - 40);
      const yEnd = reach ? 190 : camY + (gy(h) - camY) * t;
      set(el.ray, { y1: camY, x2: xEnd, y2: yEnd });
      set(el.stretch, { x1: gx(d), x2: xEnd });
      set(el.labelReal, { x: gx(d) });
      set(el.labelAvm, { x: Math.min(Math.max(xEnd, gx(d) + 90), 430) });
      el.labelAvm.style.display = reach && dPrime - d > 0.05 ? "" : "none";

      if (h === 0) {
        readout.innerHTML = `바닥 위의 점이다. 지금 화면도 <strong>실제 위치(${d.toFixed(1)} m)</strong>에 정확히 그린다.`;
      } else if (!reach) {
        readout.innerHTML = `점이 카메라와 같거나 더 높다. 선이 바닥에 닿지 않아 <strong>지금 화면 어디에도 제자리가 없다</strong>.`;
      } else if (dPrime > 13) {
        readout.innerHTML = `실제 ${d.toFixed(1)} m에 있는 점이 <strong>${dPrime.toFixed(1)} m</strong>에 그려진다. 화면 범위(약 6 m)를 벗어날 만큼 늘어난다.`;
      } else {
        readout.innerHTML = `실제 ${d.toFixed(1)} m에 있는 점이 <strong>${dPrime.toFixed(2)} m</strong>에 그려진다. ${(dPrime - d).toFixed(2)} m 바깥으로 밀린다(${(dPrime / d).toFixed(2)}배).`;
      }
    };
    Object.values(inputs).forEach((i) => i.addEventListener("input", draw));
    draw();
  }

  // ---------------------------------------------------------- compare slider
  for (const cmp of $$("[data-compare]")) {
    const range = $("[data-compare-range]", cmp);
    const update = () => cmp.style.setProperty("--pos", `${range.value}%`);
    range.addEventListener("input", update);
    update();
  }

  // ---------------------------------------------------------- lightbox
  const dialog = document.createElement("dialog");
  dialog.className = "lightbox";
  dialog.setAttribute("aria-label", "그림 크게 보기");
  dialog.innerHTML =
    '<img class="lightbox__img" alt=""><div class="lightbox__bar"><p class="lightbox__caption"></p><button type="button" class="lightbox__close">닫기</button></div>';
  document.body.append(dialog);
  const lbImg = $(".lightbox__img", dialog);
  const lbCap = $(".lightbox__caption", dialog);
  $(".lightbox__close", dialog).addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (e) => {
    if (e.target === dialog) dialog.close();
  });
  const openLightbox = (src, alt, caption) => {
    if (typeof dialog.showModal !== "function") return false;
    lbImg.src = src;
    lbImg.alt = alt || "";
    lbCap.textContent = caption || "";
    dialog.showModal();
    return true;
  };
  document.addEventListener("click", (e) => {
    const link = e.target.closest(".media-link");
    const zoom = e.target.closest("[data-zoom]");
    const trigger = link || zoom;
    if (!trigger) return;
    const img = $("img", trigger);
    const card = trigger.closest(".media-card, .explorer__figure");
    const cap = card ? $(".media-card__caption, .figure__caption", card)?.textContent : "";
    if (openLightbox(link ? link.getAttribute("href") : img.currentSrc || img.src, img.alt, cap)) e.preventDefault();
  });

  // ---------------------------------------------------------- explorer (checkpoint × scene)
  const ex = $("[data-explorer]");
  if (ex) {
    const X = JSON.parse($("[data-explorer-data]", ex).textContent);
    const ckLabel = Object.fromEntries(X.checkpoints.map((c) => [c.id, c.label]));
    const scLabel = Object.fromEntries(X.scenes.map((s) => [s.id, s.label]));
    const img = $("[data-ex-img]", ex);
    const stats = $("[data-ex-stats]", ex);
    let scene = "blender06";
    let ck = "f2";

    const deltaClass = (v, base, higherBetter = true) => {
      if (v == null || base == null) return "";
      return (higherBetter ? v >= base : v <= base) ? "stat__value--good" : "stat__value--bad";
    };

    const render = () => {
      for (const b of $$("[data-ex-scene]", ex)) b.setAttribute("aria-pressed", String(b.dataset.exScene === scene));
      for (const b of $$("[data-ex-ck]", ex)) {
        const has = Boolean(X.runs[`${scene}:${b.dataset.exCk}`]);
        b.disabled = !has;
        b.setAttribute("aria-pressed", String(b.dataset.exCk === ck));
      }
      const r = X.runs[`${scene}:${ck}`];
      if (!r) return;
      const cols = $("[data-ex-cols]", ex);
      cols.style.gridTemplateColumns = `repeat(${r.cols}, 1fr)`;
      cols.lastElementChild.hidden = r.cols < 4;
      img.src = r.img;
      img.width = r.w;
      img.height = r.h;
      img.alt = `${scLabel[scene]}, ${ckLabel[ck]} 결과 격자: 입력 영상, render, render depth, GT depth`;

      const hasDepth = r.depth_absrel_median != null;
      const bands = [
        ["0–45°", r.psnr_0_45, r.psnr_copy_0_45, r.depth_within10_0_45],
        ["45–70°", r.psnr_45_70, r.psnr_copy_45_70, r.depth_within10_45_70],
        ["70–90°", r.psnr_70_90, r.psnr_copy_70_90, r.depth_within10_70_90],
      ];
      const live = $("[data-ex-live]", ex);
      if (live) live.textContent = `${scLabel[scene]}, ${ckLabel[ck]}: PSNR ${fmt(r.psnr, 2)} dB, copy baseline ${fmt(r.psnr_copy, 2)} dB${hasDepth ? `, depth AbsRel ${fmt(r.depth_absrel_median, 3)}` : ""}`;
      stats.innerHTML = `
        <p class="stat__label">${scLabel[scene]} · ${ckLabel[ck]}</p>
        <div class="stat-big">
          <div class="stat"><p class="stat__label">PSNR</p>
            <p class="stat__value ${deltaClass(r.psnr, r.psnr_copy)}">${fmt(r.psnr, 2)} dB</p>
            <p class="stat__sub">copy baseline ${fmt(r.psnr_copy, 2)} dB</p></div>
          <div class="stat"><p class="stat__label">depth AbsRel (median)</p>
            <p class="stat__value">${hasDepth ? fmt(r.depth_absrel_median, 3) : "GT 없음"}</p>
            <p class="stat__sub">${hasDepth ? `10 % 이내 ${pct(r.depth_within10)}` : "실제 주차장 영상"}</p></div>
          <div class="stat"><p class="stat__label">depth median (pred / GT)</p>
            <p class="stat__value">${hasDepth ? `${fmt(r.depth_pred_median, 2)} / ${fmt(r.depth_gt_median, 2)} m` : "–"}</p></div>
          <div class="stat"><p class="stat__label">추론 p50 · alpha 평균</p>
            <p class="stat__value">${r.infer_ms_p50 == null ? "–" : `${fmt(r.infer_ms_p50, 0)} ms`}</p>
            <p class="stat__sub">alpha ${fmt(r.alpha_mean, 2)}</p></div>
        </div>
        <table class="band-table">
          <caption>시야각(θ) 구간별</caption>
          <thead><tr><th scope="col">θ</th><th scope="col">PSNR</th><th scope="col">copy</th><th scope="col">depth 10 % 이내</th></tr></thead>
          <tbody>${bands
            .map(
              ([n, p, c, w]) =>
                `<tr><th scope="row">${n}</th><td>${fmt(p, 2)}</td><td>${fmt(c, 2)}</td><td>${hasDepth ? pct(w) : "–"}</td></tr>`
            )
            .join("")}</tbody>
        </table>`;
    };

    ex.addEventListener("click", (e) => {
      const s = e.target.closest("[data-ex-scene]");
      const c = e.target.closest("[data-ex-ck]");
      if (s) {
        scene = s.dataset.exScene;
        const lost = !X.runs[`${scene}:${ck}`];
        if (lost) ck = "f2";
        render();
        if (lost && document.activeElement?.disabled) $('[data-ex-ck="f2"]', ex).focus();
      } else if (c && !c.disabled) {
        ck = c.dataset.exCk;
        render();
      }
    });
    render();
  }

  // ---------------------------------------------------------- drawer: 보던 위치를 지킨 채 자료를 옆에 띄움
  const drawer = $(".drawer");
  if (drawer) {
    const body = $("[data-drawer-body]", drawer);
    const title = $("#drawer-title", drawer);
    let opener = null;
    const close = () => {
      if (!drawer.open) return;
      drawer.classList.add("is-closing");
      const done = () => {
        drawer.classList.remove("is-closing");
        drawer.close();
      };
      reduce.matches ? done() : setTimeout(done, 150);
    };
    drawer.addEventListener("close", () => {
      $$("video", body).forEach((v) => v.pause());
      body.replaceChildren();
      opener?.focus({ preventScroll: true });
    });
    drawer.addEventListener("cancel", (e) => {
      e.preventDefault();
      close();
    });
    drawer.addEventListener("click", (e) => {
      if (e.target === drawer || e.target.closest("[data-drawer-close]")) close();
    });
    document.addEventListener("click", (e) => {
      const trigger = e.target.closest("[data-drawer]");
      if (!trigger || typeof drawer.showModal !== "function") return;
      const source = document.getElementById(trigger.dataset.drawer);
      if (!source) return;
      e.preventDefault();
      opener = trigger;
      const clone = source.cloneNode(true);
      clone.removeAttribute("id");
      clone.hidden = false;
      $$("[id]", clone).forEach((n) => n.removeAttribute("id"));
      $$("video", clone).forEach((v) => {
        v.removeAttribute("data-autoplay");
        v.preload = "auto";
      });
      body.replaceChildren(clone);
      title.textContent = trigger.dataset.drawerTitle || "자료";
      drawer.showModal();
      body.scrollTop = 0;
      const v = $("video", clone);
      if (v && !reduce.matches) v.play().catch(() => {});
    });
  }

  // ---------------------------------------------------------- paper figure pins
  const paper = $("[data-paper]");
  if (paper) {
    const select = (n) => {
      for (const b of $$("[data-pin]", paper)) {
        const on = b.dataset.pin === n;
        b.classList.toggle("is-active", on);
        if (b.hasAttribute("aria-pressed")) b.setAttribute("aria-pressed", String(on));
      }
      for (const li of $$("[data-pin-item]", paper)) li.classList.toggle("is-active", li.dataset.pinItem === n);
    };
    paper.addEventListener("click", (e) => {
      const b = e.target.closest("[data-pin]");
      if (b) select(b.dataset.pin);
    });
    paper.addEventListener("pointerover", (e) => {
      const b = e.target.closest(".pin");
      if (b) select(b.dataset.pin);
    });
    select("1");
  }

  // ---------------------------------------------------------- KaTeX
  const renderMath = () => {
    if (!window.katex) return false;
    for (const node of $$("[data-tex]")) {
      try {
        window.katex.render(node.dataset.tex, node, { displayMode: node.dataset.display === "true", throwOnError: false, strict: false, output: "htmlAndMathml" });
      } catch (_) {
        /* 원문 LaTeX를 그대로 둔다 */
      }
    }
    return true;
  };
  if (!renderMath()) window.addEventListener("load", renderMath, { once: true });
})();
