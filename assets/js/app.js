// app.js — 거르기·검색·페이지네이션, 탭, 현재 섹션 표시, 보이는 영상만 재생,
// 늘어짐 계산기, 비교 슬라이더, 결과 비교기, drawer, 그림 확대. 외부 라이브러리 없음.
(() => {
  "use strict";

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

  // ---------------------------------------------------------- tabs
  for (const root of $$("[data-tabs]")) {
    const tabs = $$('[role="tab"]', root);
    const panels = tabs.map((t) => document.getElementById(t.getAttribute("aria-controls"))).filter(Boolean);

    const activate = (tab, focus = false) => {
      for (const t of tabs) {
        const on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
      }
      for (const p of panels) {
        const on = p.id === tab.getAttribute("aria-controls");
        p.hidden = !on;
        if (!on) $$("video", p).forEach((v) => v.pause());
      }
      if (focus) tab.focus();
    };

    for (const t of tabs) {
      t.addEventListener("click", () => activate(t));
      t.addEventListener("keydown", (e) => {
        const i = tabs.indexOf(t);
        if (e.key === "ArrowRight") {
          e.preventDefault();
          activate(tabs[(i + 1) % tabs.length], true);
        } else if (e.key === "ArrowLeft") {
          e.preventDefault();
          activate(tabs[(i - 1 + tabs.length) % tabs.length], true);
        }
      });
    }
    const initial = tabs.find((t) => t.getAttribute("aria-selected") === "true") || tabs[0];
    if (initial) activate(initial);
  }

  // ---------------------------------------------------------- filters + search + pagination
  const counters = {
    media: (n) => `${n}개`,
    refs: (n) => `${n}건`,
  };

  for (const group of $$("[data-filter-group]")) {
    const name = group.dataset.filterGroup;
    const target = $(`[data-filter-target="${name}"]`);
    const status = $(`[data-filter-status="${name}"]`);
    const search = $(`[data-search="${name}"]`);
    const pager = $(`[data-pagination="${name}"]`);
    const pageSize = Number(target?.dataset.pageSize || 0);
    const items = target ? [...target.children] : [];
    let filter = "all";
    let page = 1;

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

    const renderPager = (totalPages) => {
      if (!pager || !pageSize) return;
      if (totalPages <= 1) {
        pager.hidden = true;
        pager.replaceChildren();
        return;
      }
      pager.hidden = false;
      pager.replaceChildren();
      for (let p = 1; p <= totalPages; p += 1) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "pagination__btn";
        btn.textContent = String(p);
        btn.setAttribute("aria-label", `${p}페이지`);
        if (p === page) btn.setAttribute("aria-current", "page");
        btn.addEventListener("click", () => {
          page = p;
          apply(false);
        });
        pager.append(btn);
      }
    };

    const apply = (resetPage = true) => {
      if (resetPage) page = 1;
      const q = (search?.value || "").trim().toLowerCase();
      const matched = [];
      for (const el of items) {
        const byFilter =
          filter === "all" ||
          el.dataset.phase === filter ||
          el.dataset.category === filter ||
          (filter === "used" && el.dataset.used === "true");
        const byText = !q || el.textContent.toLowerCase().includes(q);
        if (byFilter && byText) matched.push(el);
        else {
          el.hidden = true;
          $$("video", el).forEach((v) => v.pause());
        }
      }
      const total = matched.length;
      const totalPages = pageSize ? Math.max(1, Math.ceil(total / pageSize)) : 1;
      if (page > totalPages) page = totalPages;
      const start = pageSize ? (page - 1) * pageSize : 0;
      const end = pageSize ? start + pageSize : total;

      matched.forEach((el, idx) => {
        const show = idx >= start && idx < end;
        el.hidden = !show;
        if (!show) $$("video", el).forEach((v) => v.pause());
      });

      if (status) status.textContent = counters[name] ? counters[name](total) : `${total}건`;
      empty.hidden = total > 0;
      if (!total) {
        const label = group.querySelector('[aria-pressed="true"]')?.textContent || "";
        empty.querySelector(".empty__body").textContent = q ? `검색어 “${q}”, 분류 “${label}”` : `분류 “${label}”`;
      }
      renderPager(totalPages);
    };

    const select = (chip) => {
      for (const c of $$("[data-filter]", group)) c.setAttribute("aria-pressed", String(c === chip));
      filter = chip.dataset.filter;
      apply(true);
    };

    group.addEventListener("click", (event) => {
      const chip = event.target.closest("[data-filter]");
      if (chip) select(chip);
    });
    search?.addEventListener("input", () => apply(true));
    apply(true);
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
      const t = reach ? 1 : (505 - 40) / (gx(d) - 40);
      const yEnd = reach ? 190 : camY + (gy(h) - camY) * t;
      set(el.ray, { y1: camY, x2: xEnd, y2: yEnd });
      set(el.stretch, { x1: gx(d), x2: xEnd });
      set(el.labelReal, { x: gx(d) });
      set(el.labelAvm, { x: Math.min(Math.max(xEnd, gx(d) + 90), 430) });
      el.labelAvm.style.display = reach && dPrime - d > 0.05 ? "" : "none";

      if (h === 0) {
        readout.innerHTML = `바닥 위의 점임. 지금 화면도 <strong>실제 위치(${d.toFixed(1)} m)</strong>에 그대로 그림.`;
      } else if (!reach) {
        readout.innerHTML = `점이 카메라와 같거나 높음. 선이 바닥에 닿지 않아 <strong>지금 화면 어디에도 제자리가 없음</strong>.`;
      } else if (dPrime > 13) {
        readout.innerHTML = `실제 ${d.toFixed(1)} m 위치가 <strong>${dPrime.toFixed(1)} m</strong>에 그려짐. 화면 밖으로 밀려남.`;
      } else {
        readout.innerHTML = `실제 ${d.toFixed(1)} m 위치가 <strong>${dPrime.toFixed(2)} m</strong>에 그려짐. ${(dPrime - d).toFixed(2)} m 바깥으로 밀림(${(dPrime / d).toFixed(2)}배).`;
      }
    };
    Object.values(inputs).forEach((i) => i.addEventListener("input", draw));
    draw();
  }

  // ---------------------------------------------------------- compare slider
  const initCompares = (root = document) => {
    for (const cmp of $$("[data-compare]", root)) {
      const range = $("[data-compare-range]", cmp);
      if (!range || range.dataset.bound === "1") continue;
      range.dataset.bound = "1";
      const update = () => cmp.style.setProperty("--pos", `${range.value}%`);
      range.addEventListener("input", update);
      update();
    }
  };
  initCompares();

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

  // ---------------------------------------------------------- explorer (model × camera input)
  const ex = $("[data-explorer]");
  if (ex) {
    const X = JSON.parse($("[data-explorer-data]", ex).textContent);
    const modelLabel = Object.fromEntries(X.models.map((m) => [m.id, m.label]));
    const inputLabel = Object.fromEntries(X.inputs.map((i) => [i.id, i.label]));
    const img = $("[data-ex-img]", ex);
    const cap = $("[data-ex-caption]", ex);
    const live = $("[data-ex-live]", ex);
    let model = X.default_model || X.models[0].id;
    let input = X.default_input || X.inputs[0].id;

    const render = () => {
      for (const b of $$("[data-ex-model]", ex)) b.setAttribute("aria-pressed", String(b.dataset.exModel === model));
      for (const b of $$("[data-ex-input]", ex)) b.setAttribute("aria-pressed", String(b.dataset.exInput === input));
      const r = X.runs[`${model}:${input}`];
      if (!r) return;
      img.src = r.img;
      img.width = r.w;
      img.height = r.h;
      img.alt = r.alt || `${modelLabel[model]}, ${inputLabel[input]} AVM-SLAM top view 정지 화면`;
      if (cap && r.caption) cap.textContent = r.caption;
      if (live) live.textContent = `${modelLabel[model]}, ${inputLabel[input]} 선택`;
    };

    ex.addEventListener("click", (e) => {
      const m = e.target.closest("[data-ex-model]");
      const i = e.target.closest("[data-ex-input]");
      if (m) {
        model = m.dataset.exModel;
        render();
      } else if (i) {
        input = i.dataset.exInput;
        render();
      }
    });
    render();
  }

  // ---------------------------------------------------------- drawer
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
      const ids = trigger.dataset.drawer.split(",").map((s) => s.trim()).filter(Boolean);
      const sources = ids.map((id) => document.getElementById(id)).filter(Boolean);
      if (!sources.length) return;
      e.preventDefault();
      opener = trigger;
      const wrap = document.createElement("div");
      wrap.className = "drawer__stack";
      for (const source of sources) {
        const clone = source.cloneNode(true);
        clone.removeAttribute("id");
        clone.hidden = false;
        $$("[id]", clone).forEach((n) => n.removeAttribute("id"));
        $$("[data-bound]", clone).forEach((n) => delete n.dataset.bound);
        $$("video", clone).forEach((v) => {
          v.removeAttribute("data-autoplay");
          v.preload = "auto";
        });
        wrap.append(clone);
      }
      body.replaceChildren(wrap);
      const hasMedia = Boolean(wrap.querySelector("img, video, .compare"));
      drawer.classList.toggle("drawer--wide", hasMedia);
      initCompares(wrap);
      title.textContent = trigger.dataset.drawerTitle || "Figure";
      drawer.showModal();
      body.scrollTop = 0;
      const v = $("video", wrap);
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
      for (const el of $$("[data-pin-item]", paper)) el.classList.toggle("is-active", el.dataset.pinItem === n);
    };
    paper.addEventListener("click", (e) => {
      const b = e.target.closest("[data-pin]");
      if (b) {
        select(b.dataset.pin);
        return;
      }
      const row = e.target.closest("[data-pin-item]");
      if (row) select(row.dataset.pinItem);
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
        /* 원문 LaTeX 유지 */
      }
    }
    return true;
  };
  if (!renderMath()) window.addEventListener("load", renderMath, { once: true });
})();
