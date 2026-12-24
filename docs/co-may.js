/* Cỗ máy thời gian: 20 app chuyển động theo từng tháng.
   Trục ngang là tỷ lệ bình luận nhắc tới chi phí, trục dọc là tỷ lệ 1-2 sao, tính trên 12 tháng gần nhất. */
globalThis.TimeMachine = function (box, O, onpick) {
  "use strict";
  const { $, el, svg, num, pct, hint, still, seen } = UI;
  const M = O.months, IDS = Object.keys(O.apps), FIRST = 11, LAST = M.length - 1, SPEED = 5.2; // số tháng mỗi giây
  const NAMED = new Set(["com.duolingo", "com.quizlet.quizletandroid", "com.hellotalk", "com.earlystart.android.monkeyjunior", "us.nobarriers.elsa", "me.mycake"]);
  const roll = (a) => { let s = 0; return a.map((v, i) => (s += v - (i > 11 ? a[i - 12] : 0))); };
  const path = Object.fromEntries(IDS.map((id) => {
    const a = O.apps[id], n = roll(a.month), low = roll(a.low), cost = roll(a.aspects.Cost.said);
    return [id, M.map((_, i) => (i >= FIRST && n[i] >= 50 ? { n: n[i], low: low[i] / n[i], cost: cost[i] / n[i] } : null))];
  }));
  const monthName = (m) => { const [y, k] = m.split("-"); return `Tháng ${+k}/${y}`; };
  let at = LAST, focus = "", playing = false, frame = 0, view, last = 0;

  /* Câu mở đầu, tính trên các app có mặt ở cả hai đầu. */
  const both = IDS.filter((id) => path[id][FIRST] && path[id][LAST]);
  const mean = (i, k) => both.reduce((s, id) => s + path[id][i][k], 0) / both.length;
  $("machine-lead").textContent = `Theo thời gian, các app trôi dần lên góc phải: người ta nói nhiều hơn về tiền và cho nhiều 1–2 sao hơn. Trung bình của ${both.length} app có mặt từ năm 2019, tỷ lệ bình luận nhắc tới chi phí tăng từ ${pct(mean(FIRST, "cost"), 0)} lên ${pct(mean(LAST, "cost"), 0)}, tỷ lệ cho 1–2 sao tăng từ ${pct(mean(FIRST, "low"), 0)} lên ${pct(mean(LAST, "low"), 0)}.`;

  const stage = el("div"), play = el("button", { type: "button", class: "btn main", onclick: () => (playing ? stop() : start()) }, "Phát từ 2019");
  const slider = el("input", { type: "range", min: FIRST, max: LAST, step: 1, value: LAST, "aria-label": "Chọn tháng", oninput: (e) => { const to = +e.target.value; stop(); at = to; paint(); } });
  const when = el("output", { class: "small" }), said = el("p", { class: "small said", role: "status", style: "padding:12px 16px 0" });
  box.replaceChildren(stage, said, el("div", { class: "tools" }, play, slider, when));

  function build() {
    const W = Math.max(320, box.clientWidth || 1000), narrow = W < 620, H = narrow ? 400 : 500, L = 48, R = 22, T = 20, B = 48;
    const top = { x: 0.42, y: 0.6 }, x = (v) => L + Math.sqrt(Math.min(1, v / top.x)) * (W - L - R), y = (v) => H - B - Math.sqrt(Math.min(1, v / top.y)) * (H - T - B);
    const r = (n) => (narrow ? 0.7 : 1) * (4 + Math.sqrt(n) * 0.17);
    const g = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", height: H, role: "group", "aria-label": "Vị trí của 20 app theo tỷ lệ nhắc tới chi phí và tỷ lệ 1–2 sao" });
    const year = svg("text", { x: W - R - 6, y: H - B - 22, class: "big-year", "text-anchor": "end", "aria-hidden": "true" });
    g.append(year);
    for (const v of [0.05, 0.1, 0.2, 0.3, 0.45, 0.6]) g.append(svg("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" }), svg("text", { x: L - 8, y: y(v) + 4, class: "tick", "text-anchor": "end" }, pct(v, 0)));
    for (const v of [0.01, 0.05, 0.1, 0.2, 0.3, 0.4]) g.append(svg("line", { x1: x(v), x2: x(v), y1: T, y2: H - B, class: "grid" }), svg("text", { x: x(v), y: H - B + 18, class: "tick", "text-anchor": "middle" }, pct(v, 0)));
    g.append(svg("text", { x: W - R, y: H - 8, class: "tick strong", "text-anchor": "end" }, "Bình luận nhắc tới chi phí"), svg("text", { x: L + 8, y: T + 18, class: "tick strong" }, "Cho 1–2 sao"));
    const trail = svg("path", { class: "trail" }), ring = svg("path", { class: "ring", pathLength: 1 }), layer = svg("g");
    g.append(trail);
    const nodes = Object.fromEntries(IDS.map((id) => {
      const c = svg("circle"), t = svg("text", { "text-anchor": "middle" }), n = svg("g", { class: "bubble", onclick: () => onpick(id) }, c, t);
      t.textContent = O.apps[id].name;
      hint(n, () => { const p = spot(id, at); return p ? `${O.apps[id].name}: ${pct(p.cost, 0)} nhắc tới chi phí, ${pct(p.low, 0)} cho 1–2 sao, ${num(p.n, 0)} bình luận trong 12 tháng` : O.apps[id].name; });
      return [id, { n, c, t }];
    }));
    [...IDS].sort((a, b) => O.apps[b].n - O.apps[a].n).forEach((id) => layer.append(nodes[id].n));
    g.append(layer, ring);
    stage.replaceChildren(g);
    view = { x, y, r, W, year, trail, ring, layer, nodes };
  }

  /* Vị trí ở giữa hai tháng thì nội suy. */
  function spot(id, t) {
    const i = Math.floor(t), a = path[id][i], b = path[id][Math.min(LAST, i + 1)], k = t - i;
    if (!a || !b) return k < 0.5 ? a : b;
    return { n: a.n + (b.n - a.n) * k, low: a.low + (b.low - a.low) * k, cost: a.cost + (b.cost - a.cost) * k };
  }

  function paint() {
    const { x, y, r, W, year, trail, ring, nodes } = view, month = M[Math.round(at)];
    year.textContent = month.slice(0, 4);
    when.textContent = monthName(month);
    slider.value = Math.round(at);
    slider.setAttribute("aria-valuetext", monthName(month));
    if (!playing) play.textContent = at >= LAST ? "Phát từ 2019" : "Phát tiếp";
    const now = O.events.map((e) => [e, at - M.indexOf(e.month)]).filter(([, k]) => k >= 0 && k < 5).sort((a, b) => a[1] - b[1])[0];
    for (const id of IDS) {
      const { n, c, t } = nodes[id], p = spot(id, at);
      n.setAttribute("visibility", p ? "visible" : "hidden");
      n.classList.toggle("on", id === focus);
      if (!p) continue;
      const cx = x(p.cost), cy = y(p.low), rad = r(p.n), named = id === focus || NAMED.has(id) || (now && now[0].app === id);
      c.setAttribute("cx", cx.toFixed(1)); c.setAttribute("cy", cy.toFixed(1)); c.setAttribute("r", rad.toFixed(1));
      t.setAttribute("x", Math.max(50, Math.min(W - 50, cx)).toFixed(1)); t.setAttribute("y", (rad > 26 ? cy + 4 : cy - rad - (now && now[0].app === id ? 18 : 6)).toFixed(1));
      t.setAttribute("visibility", named ? "inherit" : "hidden");
    }
    let d = "";
    if (focus) for (let i = Math.max(FIRST, Math.floor(at) - 36); i <= at; i++) { const p = path[focus][i]; if (p) d += `${d ? "L" : "M"}${x(p.cost).toFixed(1)} ${y(p.low).toFixed(1)}`; }
    trail.setAttribute("d", d);
    /* Đợt chê nào vừa xảy ra thì khoanh bút đỏ và kể lại. */
    if (now) {
      const [e, k] = now, p = spot(e.app, at);
      said.replaceChildren(el("b", {}, `${monthName(e.month)}, ${O.apps[e.app].name}: `), `riêng tháng này 1–2 sao nhảy từ ${pct(e.before, 0)} lên ${pct(e.after, 0)}. ${(e.note || "").split(". ")[0].replace(/\.$/, "")}${e.note ? "." : ""}`);
      const rad = p ? r(p.n) + 9 : 0, cx = p ? x(p.cost) : 0, cy = p ? y(p.low) : 0;
      ring.setAttribute("d", p ? `M${cx + rad * 0.7} ${cy - rad * 0.8}C${cx - rad * 0.6} ${cy - rad * 1.7} ${cx - rad * 1.7} ${cy + rad * 0.5} ${cx - rad * 0.3} ${cy + rad}C${cx + rad * 1.2} ${cy + rad * 1.35} ${cx + rad * 1.6} ${cy - rad * 0.8} ${cx - rad * 0.1} ${cy - rad * 1.12}` : "");
      ring.setAttribute("stroke-dasharray", `${playing ? Math.min(1, k / 0.9) : 1} 2`);
    } else {
      ring.setAttribute("d", "");
      const p = focus && spot(focus, at);
      said.textContent = p ? `${monthName(month)}: ${pct(p.cost, 0)} bình luận về ${O.apps[focus].name} nhắc tới chi phí, ${pct(p.low, 0)} cho 1–2 sao.` : focus ? `${monthName(month)}: ${O.apps[focus].name} có quá ít bình luận để tính.` : "";
    }
  }

  function step(t) {
    if (!playing) return;
    at += Math.min(0.1, (t - last) / 1000) * SPEED;
    last = t;
    if (at >= LAST) { at = LAST; return stop(); }
    paint();
    frame = requestAnimationFrame(step);
  }
  function start() {
    if (at >= LAST) at = FIRST;
    playing = true; play.textContent = "Tạm dừng"; last = performance.now();
    said.setAttribute("aria-live", "off");
    frame = requestAnimationFrame(step);
  }
  function stop() {
    playing = false; cancelAnimationFrame(frame);
    said.setAttribute("aria-live", "polite");
    paint();
  }
  /* Đưa vòng tròn đang theo dõi lên trên cùng rồi vẽ lại. */
  function show() {
    if (focus) view.layer.append(view.nodes[focus].n);
    paint();
  }
  build(); paint();
  if (!still) seen(box, () => { if (at === LAST && !playing) start(); }, 0.4);
  return { focus: (id) => { focus = id; show(); }, resize: () => { build(); show(); } };
};
