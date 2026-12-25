(function () {
  "use strict";
  const { $, el, svg, num, pct, hint, place, hide, saveCSV, still, seen, copy, TERM } = UI;
  const O = globalThis.OBSERVATORY, M = O.months, APPS = O.apps, IDS = Object.keys(APPS);
  const TOPICS = Object.keys(O.topics), T = O.topics;
  const ASPECT = { Lesson_Quality: "Bài học", App_Performance: "Ứng dụng", Cost: "Chi phí" };
  const sum = (a) => a.reduce((x, y) => x + y, 0);
  const quarter = (m) => { const [y, k] = m.split("-"); return `${y}-Q${Math.ceil(k / 3)}`; };
  const monthName = (m) => { const [y, k] = m.split("-"); return `tháng ${+k}/${y}`; };
  const quarterName = (q) => { const [y, k] = q.split("-Q"); return `quý ${k}/${y}`; };
  const QUARTERS = [...new Set(M.map(quarter))], Q_OF = M.map((m) => QUARTERS.indexOf(quarter(m)));
  const byQuarter = (a) => { const out = QUARTERS.map(() => 0); a.forEach((v, i) => (out[Q_OF[i]] += v)); return out; };
  const lowShare = (id) => sum(APPS[id].low) / APPS[id].n;
  const topicShare = (id, t) => sum(APPS[id].topics[t]) / sum(APPS[id].bad);
  const MEAN = Object.fromEntries(TOPICS.map((t) => [t, sum(IDS.map((id) => topicShare(id, t))) / IDS.length]));
  /* Càng nhiều lời chê thì càng đi từ kem sang cam rồi đỏ. */
  const shade = (p, cap) => {
    const k = Math.min(1, p / cap) * 2;
    return k <= 1 ? `color-mix(in oklab, var(--bad-2) ${Math.round(k * 100)}%, var(--cell))` : `color-mix(in oklab, var(--bad) ${Math.round((k - 1) * 100)}%, var(--bad-2))`;
  };

  $("total").textContent = num(O.total, 0);
  $("crawled").textContent = O.crawled.split("-").reverse().join("/");

  let current = "com.quizlet.quizletandroid", versus = "", topic = "", machine;

  /* ---- sổ điểm ---- */
  const groups = [...new Set(IDS.map((id) => APPS[id].group))];
  const ordered = groups.flatMap((g) => IDS.filter((id) => APPS[id].group === g).sort((a, b) => APPS[b].n - APPS[a].n));
  const pins = new Map(O.events.map((e) => [`${e.app}|${quarter(e.month)}`, e]));
  (function book() {
    const years = [...new Set(M.map((m) => m.slice(0, 4)))];
    const head = el("tr", {}, el("th", { scope: "col" }, "Ứng dụng"), ...years.map((y) => el("th", { scope: "col", colspan: 4, class: "year" }, y)));
    const rows = ordered.map((id) => {
      const a = APPS[id], n = byQuarter(a.month), low = byQuarter(a.low);
      const cells = QUARTERS.map((q, i) => {
        const first = q.endsWith("Q1") ? "first" : "";
        if (n[i] < 20) return el("td", { class: first });
        const e = pins.get(`${id}|${q}`), p = low[i] / n[i];
        const td = el("td", { class: "on " + first, style: `background:${shade(p, 0.4)};--i:${i}`, onclick: () => choose(id, true) }, e ? el("b", { class: "pin" }) : "");
        return hint(td, `${a.name}, ${quarterName(q)}: ${pct(p, 0)} cho 1–2 sao, ${num(n[i], 0)} bình luận${e ? `. Đợt chê ${monthName(e.month)}: ${pct(e.after, 0)}` : ""}`);
      });
      return el("tr", { "data-app": id }, el("th", { scope: "row" }, el("button", { type: "button", onclick: () => choose(id, true) }, a.name)), ...cells);
    });
    $("book").replaceChildren(el("thead", {}, head), el("tbody", {}, ...rows));
    const box = $("book").parentElement;
    box.scrollLeft = box.scrollWidth; // màn hình hẹp: hiện những năm gần nhất trước
    if (!still) { $("book").classList.add("waiting"); seen(box, () => $("book").classList.replace("waiting", "go"), 0.1); }
    $("ramp").style.background = `linear-gradient(90deg, var(--cell), var(--bad-2), var(--bad))`;
  })();

  /* ---- chọn ứng dụng ---- */
  const options = () => ordered.map((id) => el("option", { value: id }, APPS[id].name));
  $("pick").append(...options());
  $("versus").append(el("option", { value: "" }, "không so sánh"), ...options());
  $("pick").addEventListener("change", (e) => choose(e.target.value));
  $("versus").addEventListener("change", (e) => { versus = e.target.value; draw(); });

  function choose(id, jump) {
    current = id;
    if (versus === id) versus = "";
    topic = "";
    draw();
    if (jump) $("app").scrollIntoView();
  }

  /* Gom theo tháng nếu app có đủ bình luận, nếu không thì theo quý. */
  function series(id, monthly) {
    const a = APPS[id];
    const n = monthly ? a.month : byQuarter(a.month), low = monthly ? a.low : byQuarter(a.low);
    return (monthly ? M : QUARTERS).map((t, i) => ({ t, n: n[i], p: n[i] >= 20 ? low[i] / n[i] : null }));
  }
  const dense = (id) => { const on = APPS[id].month.filter((v) => v > 0); return on.filter((v) => v >= 30).length > 0.75 * on.length; };

  function drawLine() {
    const ids = [current, versus].filter(Boolean), monthly = ids.every(dense);
    const all = ids.map((id) => series(id, monthly));
    const has = all[0].map((_, i) => all.some((s) => s[i].p !== null));
    const from = has.indexOf(true), to = has.lastIndexOf(true);
    const data = all.map((s) => s.slice(from, to + 1)), len = to - from + 1;
    const W = Math.max(320, $("line").clientWidth || 1000), narrow = W < 620, H = narrow ? 260 : 310;
    const L = 44, R = 14, TOP = narrow ? 62 : 46, B = 30, top = Math.max(0.1, ...data.flat().map((d) => d.p || 0));
    const step = top > 0.5 ? 0.2 : top > 0.25 ? 0.1 : 0.05, max = Math.ceil((top * 1.05) / step) * step;
    const x = (i) => L + (len === 1 ? (W - L - R) / 2 : (i * (W - L - R)) / (len - 1)), y = (p) => TOP + (1 - p / max) * (H - TOP - B);
    const name = monthly ? monthName : quarterName;
    const g = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", height: H, role: "img", tabindex: 0, "aria-label": `Dùng phím mũi tên để đọc từng mốc. Tỷ lệ 1–2 sao theo ${monthly ? "tháng" : "quý"} của ${ids.map((id) => APPS[id].name).join(" và ")}` });
    for (let v = 0; v <= max + 1e-9; v += step)
      g.append(svg("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" }), svg("text", { x: L - 8, y: y(v) + 4, class: "tick", "text-anchor": "end" }, pct(v, 0)));
    const labels = data[0].map((d, i) => [d.t, i]).filter(([t]) => (len <= 16 && monthly ? true : monthly ? t.endsWith("-01") : t.endsWith("Q1")));
    const skip = Math.ceil(labels.length / (W / (len <= 16 && monthly ? 62 : 48)));
    labels.forEach(([t, i], k) => { if (k % skip === 0) g.append(svg("text", { x: x(i), y: H - 8, class: "tick", "text-anchor": i === len - 1 ? "end" : "middle" }, len <= 16 && monthly ? `${+t.slice(5)}/${t.slice(2, 4)}` : t.slice(0, 4))); });
    /* Nhãn của các đợt chê. Nhãn nào chạm nhãn trước thì lùi xuống dòng còn trống. */
    const edge = [-Infinity, -Infinity, -Infinity];
    O.events.filter((e) => e.app === current).map((e) => [e, data[0].findIndex((d) => d.t === (monthly ? e.month : quarter(e.month)))]).filter(([, i]) => i >= 0).sort((a, b) => a[1] - b[1]).forEach(([e, i]) => {
      const label = `${+e.month.slice(5)}/${e.month.slice(0, 4)}: ${pct(e.after, 0)}`, wide = label.length * 7.6;
      const end = x(i) > W - 60 ? "end" : x(i) < 60 ? "start" : "middle", left = x(i) - (end === "end" ? wide : end === "start" ? 0 : wide / 2);
      const row = Math.max(0, edge.findIndex((v) => left > v + 6));
      edge[row] = left + wide;
      g.append(svg("line", { x1: x(i), x2: x(i), y1: 26 + row * 16, y2: H - B, class: "mark-line" }), svg("text", { x: x(i), y: 20 + row * 16, class: "tick strong", "text-anchor": end }, label));
    });
    data.forEach((s, k) => {
      let d = "", pen = false;
      s.forEach((p, i) => { if (p.p === null) pen = false; else { d += `${pen ? "L" : "M"}${x(i).toFixed(1)} ${y(p.p).toFixed(1)}`; pen = true; } });
      g.append(svg("path", { d, class: "s" + (k + 1), fill: "none" }));
      s.forEach((p, i) => { if (p.p !== null && (len <= 40 || (s[i - 1]?.p ?? null) === null && (s[i + 1]?.p ?? null) === null)) g.append(svg("circle", { cx: x(i), cy: y(p.p), r: 3.6, class: "dot" + (k + 1) })); });
    });
    const cross = svg("line", { y1: TOP, y2: H - B, class: "cross", visibility: "hidden" });
    const pad = svg("rect", { x: L - 10, y: 0, width: W - L - R + 20, height: H, fill: "transparent" });
    let at = len - 1;
    const show = (i, cx, cy) => {
      at = i;
      cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i)); cross.setAttribute("visibility", "visible");
      const cap = name(data[0][i].t);
      place(cap[0].toUpperCase() + cap.slice(1) + ". " + data.map((s, k) => `${APPS[ids[k]].name}: ${s[i].p === null ? "quá ít bình luận" : `${pct(s[i].p, 0)} của ${num(s[i].n, 0)}`}`).join(". "), cx, cy);
    };
    const move = (e) => {
      const box = g.getBoundingClientRect(), px = ((e.clientX - box.left) * W) / box.width;
      show(Math.max(0, Math.min(len - 1, Math.round(((px - L) / (W - L - R)) * (len - 1)))), e.clientX, e.clientY);
    };
    /* Bàn phím: mũi tên trái, phải để đi qua từng mốc. */
    g.addEventListener("keydown", (e) => {
      const to = { ArrowLeft: at - 1, ArrowRight: at + 1, Home: 0, End: len - 1 }[e.key];
      if (to === undefined) return;
      e.preventDefault();
      const i = Math.max(0, Math.min(len - 1, to)), box = g.getBoundingClientRect();
      show(i, box.left + (x(i) * box.width) / W, box.top + TOP + 40);
    });
    g.addEventListener("blur", () => { cross.setAttribute("visibility", "hidden"); hide(); });
    pad.addEventListener("pointermove", move);
    pad.addEventListener("pointerdown", move);
    pad.addEventListener("pointerleave", () => { cross.setAttribute("visibility", "hidden"); hide(); });
    g.append(cross, pad);
    $("line").replaceChildren(g);
    $("line-title").textContent = `Tỷ lệ cho 1–2 sao theo ${monthly ? "tháng" : "quý"}`;
    $("line-legend").replaceChildren(...(ids.length > 1 ? ids.map((id, k) => el("span", {}, el("i", { style: `background:var(--s${k + 1})` }), APPS[id].name)) : []));
  }

  function drawTopics() {
    const rows = TOPICS.map((t) => [t, topicShare(current, t)]).sort((a, b) => b[1] - a[1]);
    if (!topic) topic = (rows.find(([t]) => O.quotes[current][t].length) || rows[0])[0];
    const max = Math.max(...rows.map((r) => r[1]), ...TOPICS.map((t) => MEAN[t]));
    $("topics").replaceChildren(...rows.map(([t, p]) => {
      const track = el("span", { class: "area" }, el("i", { style: `width:${(p / max) * 100}%` }), el("u", { style: `left:${(MEAN[t] / max) * 100}%` }));
      return hint(el("button", { type: "button", class: "topic", "aria-pressed": String(t === topic), onclick: () => { topic = t; drawTopics(); remember(); } }, el("span", {}, T[t]), track, el("b", {}, pct(p, 0))),
        `${T[t]}: ${pct(p)} lời chê về ${APPS[current].name}, trung bình 20 app là ${pct(MEAN[t])}`);
    }));
    $("quote-title").textContent = `Người dùng nói gì về “${T[topic].toLowerCase()}”`;
    const list = O.quotes[current][topic];
    $("quotes").replaceChildren(...(list.length
      ? list.map(([text, stars, m]) => el("blockquote", {}, el("p", {}, text), el("footer", { class: "small soft" }, `${stars} sao, ${monthName(m)}`)))
      : [el("p", { class: "soft" }, "Chưa có trích dẫn phù hợp cho chủ đề này. Chọn một chủ đề khác.")]));
  }

  function drawAspects() {
    const a = APPS[current].aspects;
    $("aspects").replaceChildren(...Object.keys(ASPECT).map((k) => {
      const said = sum(a[k].said), bad = sum(a[k].bad), good = sum(a[k].good), track = el("div", { class: "track" });
      [["tệ", bad, "--bad", "--page"], ["bình thường", said - bad - good, "--mid", "--on-mid"], ["tốt", good, "--good", "--page"]].forEach(([w, v, c, ink]) => {
        if (v) track.append(hint(el("span", { style: `flex:${v / said};background:var(${c});color:var(${ink})` }, v / said > 0.07 ? pct(v / said, 0) : ""), `${ASPECT[k]}, ${w}: ${num(v, 0)} bình luận (${pct(v / said)})`));
      });
      return el("div", { class: "bar" }, el("div", {}, ASPECT[k]), track, el("div", { class: "end" }, `${pct(said / APPS[current].n, 0)} nhắc tới`));
    }));
  }

  function draw() {
    const a = APPS[current], on = a.month.map((v, i) => (v ? i : -1)).filter((i) => i >= 0);
    $("pick").value = current;
    $("versus").value = versus;
    $("app-name").textContent = a.name;
    $("app-line").textContent = `${num(a.n, 0)} bình luận từ ${monthName(M[on[0]])} đến ${monthName(M[on.at(-1)])}. ${pct(lowShare(current))} cho 1–2 sao. Điểm trên cửa hàng hiện là ${num(a.store)}.`;
    document.querySelectorAll("#book tr[data-app]").forEach((r) => r.classList.toggle("chosen", r.dataset.app === current));
    drawLine(); drawTopics(); drawAspects();
    if (machine) machine.focus(current);
    remember();
  }

  const address = () => `#app=${current}${versus ? `&vs=${versus}` : ""}${topic ? `&topic=${topic}` : ""}`;
  function remember() {
    $("shared").textContent = "";
    try { history.replaceState(null, "", address()); } catch (_) { /* trang mở trong khung không cho đổi địa chỉ */ }
  }
  $("share").addEventListener("click", () => {
    copy(location.href.split("#")[0] + address(), $("shared"), "Đã chép liên kết tới đúng app và chủ đề này.");
  });
  $("csv").addEventListener("click", () => {
    const rows = [current, versus].filter(Boolean).flatMap((id) => {
      const a = APPS[id];
      return M.map((m, i) => a.month[i] && [`"${a.name}"`, m, a.month[i], a.low[i], (a.low[i] / a.month[i]).toFixed(4), a.bad[i], ...TOPICS.map((t) => a.topics[t][i])].join(",")).filter(Boolean);
    });
    saveCSV(`dai_quan_sat_${current.split(".").at(-1)}.csv`, [["ung_dung", "thang", "so_binh_luan", "so_1_2_sao", "ty_le_1_2_sao", "so_loi_che", ...TOPICS.map((t) => "chu_de_" + t)].join(","), ...rows]);
  });

  /* ---- các đợt chê ---- */
  $("events").replaceChildren(...O.events.map((e) => {
    const day = e.peak[1] / e.low > 0.5 ? ` ${num(e.peak[1], 0)} trong ${num(e.low, 0)} đánh giá thấp đến trong riêng ngày ${e.peak[0].split("-").reverse().join("/")}.` : "";
    const note = e.note || `Người dùng nói nhiều nhất về ${e.topics.slice(0, 2).map(([t]) => TERM[t]).join(" và ")}.`;
    const bar = el("div", { class: "jump", role: "img", "aria-label": `Từ ${pct(e.before, 0)} lên ${pct(e.after, 0)}` },
      el("i", { style: `left:${e.before * 100}%;width:${(e.after - e.before) * 100}%` }), el("b", { class: "from", style: `left:${e.before * 100}%` }), el("b", { class: "to", style: `left:${e.after * 100}%` }));
    return el("article", { class: "event" },
      el("div", {}, el("h3", {}, el("button", { type: "button", class: "link", onclick: () => choose(e.app, true) }, APPS[e.app].name)), el("p", { class: "small soft" }, monthName(e.month))),
      el("div", { class: "stack", style: "gap:4px" }, bar, el("p", { class: "small soft" }, `1–2 sao tăng từ ${pct(e.before, 0)} lên ${pct(e.after, 0)}, ${num(e.n, 0)} bình luận`)),
      el("div", { class: "stack", style: "gap:6px" }, el("p", {}, note + day), e.terms.length ? el("p", { class: "small soft" }, "Cụm từ tăng mạnh: " + e.terms.map(([t]) => t).join(", ")) : ""));
  }));

  /* ---- ma trận chủ đề ---- */
  (function matrix() {
    const top = (k) => IDS.filter((id) => TOPICS.every((t) => topicShare(id, k) >= topicShare(id, t))).length;
    $("lead").textContent = `Chuyện phải trả tiền đứng đầu ở ${top("price")} app, lỗi và lag đứng đầu ở ${top("bug")} app. `;
    const cols = [...TOPICS].sort((a, b) => MEAN[b] - MEAN[a]);
    $("matrix").replaceChildren(
      el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Ứng dụng"), ...cols.map((t) => el("th", { scope: "col" }, T[t])))),
      el("tbody", {}, ...ordered.map((id) => el("tr", {}, el("th", { scope: "row" }, el("button", { type: "button", class: "link", onclick: () => choose(id, true) }, APPS[id].name)),
        ...cols.map((t) => { const p = topicShare(id, t); return hint(el("td", { class: Math.min(p, 0.45) / 0.375 > 0.71 ? "hot" : "", style: `background:${shade(Math.min(p, 0.45), 0.75)}`, onclick: () => { choose(id, true); topic = t; drawTopics(); } }, p >= 0.005 ? pct(p, 0) : ""), `${APPS[id].name}, ${T[t].toLowerCase()}: ${pct(p)} lời chê`); })))));
  })();

  /* ---- số sao và lời chê ---- */
  const V = O.validation;
  $("hidden").textContent = `${Math.round(V.hidden.of_all_complaints * 10)}/10`;
  $("auc").textContent = pct(V.auc, 0);
  $("nval").textContent = num(V.n, 0);
  $("stars").replaceChildren(...[5, 4, 3, 2, 1].map((s) => {
    const r = V.by_stars[s];
    return hint(el("div", { class: "hbar red" }, el("div", {}, `${s} sao`), el("div", { class: "area" }, el("i", { style: `width:calc((100% - 62px) * ${r.complaint})` }), el("b", {}, pct(r.complaint, 0)))), `${num(Math.round(r.complaint * r.n), 0)} trong ${num(r.n, 0)} bình luận ${s} sao có lời chê`);
  }));

  const want = new URLSearchParams(location.hash.slice(1));
  if (APPS[want.get("app")]) current = want.get("app");
  if (APPS[want.get("vs")] && want.get("vs") !== current) versus = want.get("vs");
  if (O.topics[want.get("topic")]) topic = want.get("topic");
  machine = TimeMachine($("machine"), O, choose);
  draw();
  /* Đi từ trang khác tới bằng liên kết có sẵn app thì mở đúng phần chi tiết. */
  if (want.get("app") && performance.getEntriesByType("navigation")[0]?.type === "navigate") $("app").scrollIntoView();
  let wait;
  addEventListener("resize", () => { clearTimeout(wait); wait = setTimeout(() => { drawLine(); machine.resize(); }, 120); });
})();
