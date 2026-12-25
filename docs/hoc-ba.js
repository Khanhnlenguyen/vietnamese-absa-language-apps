(function () {
  "use strict";
  const { $, el, svg, num, pct, hint, segment, write, copy, TERM } = UI;
  const O = globalThis.OBSERVATORY, APPS = O.apps, YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026];
  const SUBJECT = { Lesson_Quality: "Bài học", App_Performance: "Ứng dụng", Cost: "Chi phí" }, KEYS = Object.keys(SUBJECT);
  /* Xếp loại: điểm trung bình tối thiểu và điểm thấp nhất cho phép ở mỗi môn. */
  const RANKS = [["Giỏi", 8, 6.5], ["Khá", 6.5, 5], ["Trung bình", 5, 3.5], ["Yếu", 3.5, 2], ["Kém", 0, 0]];
  const round = (x) => Math.round(x * 10) / 10, sum = (a) => a.reduce((x, y) => x + y, 0);
  const show = (x) => (x === null ? "–" : num(x));
  const grade = (id, k, i) => { const [m, n] = APPS[id].grade[k][i]; return n >= 20 ? round(m * 2) : null; };
  const mean = (xs) => (xs.some((x) => x === null) ? null : round(sum(xs) / xs.length));
  const place = (avg, low) => RANKS.findIndex(([, a, b]) => avg >= a && low >= b);
  const CARDS = Object.fromEntries(Object.keys(APPS).map((id) => {
    const marks = Object.fromEntries(KEYS.map((k) => [k, [...YEARS, 0].map((_, i) => grade(id, k, i))]));
    const avg = [...YEARS, 0].map((_, i) => mean(KEYS.map((k) => marks[k][i])));
    const all = KEYS.map((k) => marks[k][8]), rank = place(avg[8], Math.min(...all));
    return [id, { marks, avg, all, rank, held: place(avg[8], 10) < rank }];
  }));
  const total = (id) => sum(KEYS.map((k) => APPS[id].grade[k][8][0]));
  const order = Object.keys(APPS).sort((a, b) => total(b) - total(a));
  let current = "com.duolingo";

  $("total").textContent = num(O.total, 0);
  $("crawled").textContent = O.crawled.split("-").reverse().join("/");
  $("rules").textContent = RANKS.slice(0, 4).map(([n, a, b]) => `${n} từ ${num(a, a % 1 ? 1 : 0)} và không môn nào dưới ${num(b, b % 1 ? 1 : 0)}`).join("; ") + "; còn lại là Kém.";

  /* Lời phê ghép từ số liệu theo mẫu có sẵn. */
  function remark(id) {
    const { marks, avg, rank, held } = CARDS[id], now = KEYS.map((k) => [SUBJECT[k], marks[k][8], k]).sort((a, b) => b[1] - a[1]);
    const [best, , worst] = now, out = [`Học tốt môn ${best[0]} (${show(best[1])}).`];
    out.push(worst[1] < 5 ? `Môn ${worst[0]} dưới trung bình (${show(worst[1])})${held ? ", vì môn này mà bị hạ một bậc xếp loại" : ""}.` : `Môn ${worst[0]} thấp nhất (${show(worst[1])}) nhưng vẫn đạt.`);
    const on = avg.slice(0, 8).map((v, i) => (v === null ? -1 : i)).filter((i) => i >= 0), a = on[0], b = on.at(-1);
    if (on.length > 1) {
      const move = KEYS.map((k) => [SUBJECT[k], round(marks[k][b] - marks[k][a])]).sort((x, y) => Math.abs(y[1]) - Math.abs(x[1]))[0];
      out.push(Math.abs(move[1]) >= 0.4 ? `Từ năm ${YEARS[a]} đến ${YEARS[b]}, môn ${move[0]} ${move[1] > 0 ? "tăng" : "giảm"} ${num(Math.abs(move[1]))} điểm.` : `Giữ phong độ đều từ năm ${YEARS[a]} đến ${YEARS[b]}.`);
    }
    out.push(`Bị nhắc nhở nhiều nhất về chuyện ${TERM[complaint(id)]}.`);
    return out.join(" ");
  }
  const complaint = (id) => Object.keys(O.topics).sort((x, y) => sum(APPS[id].topics[y]) - sum(APPS[id].topics[x]))[0];

  function draw(flip) {
    const a = APPS[current], c = CARDS[current], first = O.months[a.month.findIndex((v) => v)], name = RANKS[c.rank][0];
    $("pick").value = current;
    const cell = (v, extra = "") => el("td", { class: `n ink-mark ${extra}${v !== null && v < 5 ? " bad" : ""}` }, show(v));
    const table = el("table", { class: "marks" },
      el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Môn"), ...YEARS.map((y) => el("th", { scope: "col", class: "n" }, String(y))), el("th", { scope: "col", class: "n" }, "Cả quá trình"))),
      el("tbody", {}, ...KEYS.map((k) => el("tr", {}, el("th", { scope: "row" }, SUBJECT[k]), ...c.marks[k].map((v, i) => hint(cell(v, i === 8 ? "last" : ""), `${SUBJECT[k]}, ${i === 8 ? "cả quá trình" : "năm " + YEARS[i]}: ${num(a.grade[k][i][1], 0)} bình luận nhắc tới`)))),
        el("tr", { class: "avg" }, el("th", { scope: "row" }, "Trung bình"), ...c.avg.map((v, i) => cell(v, i === 8 ? "last" : "")))));
    const facts = [["Khối", a.group], ["Vào sổ", `tháng ${+first.slice(5)}/${first.slice(0, 4)}`], ["Số bình luận", num(a.n, 0)], ["Điểm cửa hàng", `${num(a.store)} sao`], ["Hạng trong lớp", `${order.indexOf(current) + 1} trên ${order.length}`]];
    const note = el("p", { class: "remark" });
    $("report").replaceChildren(
      el("div", { class: "cover" }, el("p", { class: "small soft" }, "Học bạ"), el("h2", { class: "student" }, a.name),
        el("dl", {}, ...facts.flatMap(([k, v]) => [el("dt", {}, k), el("dd", {}, v)])),
        el("p", { class: `stamp${c.rank > 2 ? " low" : ""}` }, el("small", {}, "Xếp loại"), name)),
      el("div", { class: "inside" }, el("div", { class: "scroll", tabindex: 0, role: "region", "aria-label": "Bảng điểm theo năm" }, table), spark(c),
        el("div", { class: "phe" }, el("b", { class: "small" }, "Lời phê"), note),
        el("div", { class: "sign" }, el("span", { class: "small soft" }, "Người chấm: mô hình của Nhóm 08"), signature())));
    write(note, remark(current), 350);
    if (flip) { const r = $("report"); r.classList.remove("flip", "back"); void r.offsetWidth; r.classList.add(flip > 0 ? "flip" : "back"); }
    try { history.replaceState(null, "", "#app=" + current); } catch (_) { /* trang mở trong khung */ }
    $("status").textContent = "";
    document.querySelectorAll("#rank tr[data-app]").forEach((r) => r.classList.toggle("chosen", r.dataset.app === current));
  }

  /* Đường điểm ba môn qua các năm, vẽ như kẻ tay trên giấy ô ly. */
  function spark(c) {
    const room = $("report").clientWidth - (innerWidth > 820 ? 360 : 40), W = Math.max(280, Math.min(640, room)), H = 190, L = 26, R = 86, T = 12, B = 26, x = (i) => L + (i * (W - L - R)) / 7, y = (v) => T + (1 - (v - 2) / 8) * (H - T - B);
    const g = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, class: "years", role: "img", "aria-label": "Đường điểm ba môn theo năm. Số liệu có trong bảng phía trên." });
    for (const v of [2, 5, 8, 10]) g.append(svg("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" }), svg("text", { x: L - 7, y: y(v) + 4, class: "tick", "text-anchor": "end" }, String(v)));
    YEARS.forEach((yr, i) => g.append(svg("text", { x: x(i), y: H - 6, class: "tick", "text-anchor": "middle" }, W < 480 ? "’" + String(yr).slice(2) : String(yr))));
    const ends = [];
    KEYS.forEach((k, j) => {
      let d = "", pen = false, last = -1;
      c.marks[k].slice(0, 8).forEach((v, i) => { if (v === null) { pen = false; return; } d += `${pen ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)}`; pen = true; last = i; });
      if (last < 0) return;
      g.append(svg("path", { d, class: `subject m${j + 1}`, pathLength: 1, style: `animation-delay:${200 + j * 250}ms` }));
      c.marks[k].slice(0, 8).forEach((v, i) => { if (v !== null) g.append(svg("circle", { cx: x(i), cy: y(v), r: 3.4, class: `spot m${j + 1}` })); });
      ends.push([y(c.marks[k][last]), SUBJECT[k], x(last)]);
    });
    /* Tên môn đứng cuối đường, tách nhau ít nhất 16 điểm ảnh. */
    ends.sort((a, b) => a[0] - b[0]);
    ends.forEach((e, i) => { if (i) e[0] = Math.max(e[0], ends[i - 1][0] + 16); g.append(svg("text", { x: e[2] + 10, y: e[0] + 4, class: "tick strong" }, e[1])); });
    return g;
  }
  const signature = () => svg("svg", { viewBox: "0 0 150 50", class: "signature", "aria-hidden": "true" }, svg("path", { pathLength: 1, d: "M8 34C18 8 30 4 28 20C26 36 14 44 20 30C28 14 40 18 38 30C37 38 46 32 50 24C54 18 58 22 55 30C53 38 64 30 70 22C76 14 82 14 78 26C75 36 88 32 96 22C104 12 116 14 108 24C98 36 60 42 34 44C80 38 120 34 144 30" }));

  /* ---- xếp hạng cả lớp ---- */
  const held = order.filter((id) => CARDS[id].held && KEYS[CARDS[id].all.indexOf(Math.min(...CARDS[id].all))] === "Cost").length;
  const under = order.filter((id) => CARDS[id].all[2] < 5).length;
  $("rank-title").textContent = `Chi phí kéo ${held} trên ${order.length} app xuống một bậc`;
  $("rank-lead").textContent = `Tính riêng điểm trung bình thì ${order.filter((id) => CARDS[id].avg[8] >= 6.5).length} app đủ mức Khá. Nhưng ${under} app có môn Chi phí dưới 5 điểm nên chỉ còn ${order.filter((id) => CARDS[id].rank === 1).length} app giữ được. Không app nào đạt loại Giỏi.`;
  const COLS = [["avg", "Trung bình"], ...KEYS.map((k) => [k, SUBJECT[k]])];
  segment($("sort"), COLS, (key) => {
    const v = (id) => (key === "avg" ? CARDS[id].avg[8] : CARDS[id].marks[key][8]);
    const raw = (id) => (key === "avg" ? total(id) : APPS[id].grade[key][8][0]);
    const ids = [...order].sort((a, b) => raw(b) - raw(a));
    $("rank").replaceChildren(
      el("thead", {}, el("tr", {}, el("th", { scope: "col", class: "n" }, "Hạng"), el("th", { scope: "col" }, "Ứng dụng"), el("th", { scope: "col", class: "dots" }, COLS.find(([k]) => k === key)[1]), ...KEYS.map((k) => el("th", { scope: "col", class: "n" }, SUBJECT[k])), el("th", { scope: "col" }, "Xếp loại"))),
      el("tbody", {}, ...ids.map((id, i) => el("tr", { "data-app": id, class: id === current ? "chosen" : "" },
        el("td", { class: "n" }, String(i + 1)), el("th", { scope: "row" }, el("button", { type: "button", class: "link", onclick: () => go(id, true) }, APPS[id].name)),
        el("td", { class: "dots" }, el("div", { class: "hbar plain-bar" }, el("div", { class: "area" }, el("i", { style: `width:calc((100% - 44px) * ${v(id) / 10});background:var(${v(id) < 5 ? "--bad" : "--good"})` }), el("b", {}, show(v(id)))))),
        ...KEYS.map((k) => { const m = CARDS[id].marks[k][8]; return el("td", { class: "n" + (m < 5 ? " bad" : "") }, show(m)); }),
        el("td", {}, RANKS[CARDS[id].rank][0])))));
  });

  function go(id, jump) {
    const dir = order.indexOf(id) >= order.indexOf(current) ? 1 : -1, same = id === current;
    current = id;
    draw(same ? 0 : dir);
    if (jump) document.querySelector("main").scrollIntoView();
  }
  $("pick").append(...order.map((id) => el("option", { value: id }, APPS[id].name)));
  $("pick").addEventListener("change", (e) => go(e.target.value));
  const turn = (d) => { const id = order[(order.indexOf(current) + d + order.length) % order.length]; current = id; draw(d); };
  $("prev").addEventListener("click", () => turn(-1));
  $("next").addEventListener("click", () => turn(1));
  $("share").addEventListener("click", () => copy(location.href.split("#")[0] + "#app=" + current, $("status"), "Đã chép liên kết tới học bạ này."));

  /* ---- ảnh học bạ, vẽ lại trên canvas ---- */
  $("save").addEventListener("click", async () => {
    const W = 1200, k = document.createElement("canvas"), g = k.getContext("2d"), a = APPS[current], c = CARDS[current];
    const INK = "#0f2742", SOFT = "#4a5f78", RED = "#c81e1e", hand = (s) => `${s}px "Patrick Hand"`, font = (s, w = 400) => `${w} ${s}px Lexend`;
    await Promise.all([hand(40), font(30), font(30, 650)].map((f) => document.fonts.load(f, "Học bạ ứng dụng")));
    const text = (s, x, y, f, color = INK, align = "left") => { g.font = f; g.fillStyle = color; g.textAlign = align; g.fillText(s, x, y); };
    /* Ngắt lời phê thành từng dòng trước, vì chiều cao ảnh tùy theo số dòng. */
    const lines = [""];
    g.font = hand(50);
    for (const w of remark(current).split(" ")) { const now = lines.at(-1), next = now ? `${now} ${w}` : w; if (now && g.measureText(next).width > W - 260) lines.push(w); else lines[lines.length - 1] = next; }
    const H = 1150 + lines.length * 64;
    k.width = W; k.height = H;
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, W, H);
    for (let i = 0; i <= W; i += 15) { g.fillStyle = i % 60 ? "#e7f1fa" : "#b9d4ec"; g.fillRect(i, 0, 1, H); }
    for (let i = 0; i <= H; i += 15) { g.fillStyle = i % 60 ? "#e7f1fa" : "#b9d4ec"; g.fillRect(0, i, W, 1); }
    g.fillStyle = "#ffffff"; g.fillRect(75, 75, W - 150, H - 150);
    g.strokeStyle = INK; g.lineWidth = 3; g.strokeRect(75, 75, W - 150, H - 150);
    text("Học bạ app học ngoại ngữ", 130, 165, font(30), SOFT);
    text(a.name, 130, 268, hand(104));
    text(`${num(a.n, 0)} bình luận Google Play, hạng ${order.indexOf(current) + 1} trên ${order.length}`, 130, 330, font(28), SOFT);
    g.save(); g.translate(930, 235); g.rotate(-0.12); g.strokeStyle = RED; g.lineWidth = 6; g.strokeRect(-135, -72, 270, 144);
    text("Xếp loại", 0, -24, font(26), RED, "center"); text(RANKS[c.rank][0], 0, 40, font(RANKS[c.rank][0].length > 6 ? 42 : 60, 650), RED, "center"); g.restore();
    const X = (i) => 345 + i * 79, rowY = (i) => 470 + i * 92, line = (y, w = 1.5) => { g.fillStyle = INK; g.fillRect(130, y, W - 260, w); };
    line(430, 3);
    YEARS.forEach((y, i) => text(String(y), X(i), 412, font(23), SOFT, "center"));
    text("Tất cả", 1025, 412, font(23, 600), INK, "center");
    [...KEYS.map((q) => [SUBJECT[q], c.marks[q]]), ["Trung bình", c.avg]].forEach(([n, marks], i) => {
      text(n, 130, rowY(i) + 32, font(29, i === 3 ? 650 : 450));
      marks.forEach((v, j) => text(show(v), j === 8 ? 1025 : X(j), rowY(i) + 36, hand(j === 8 ? 58 : 42), v === null ? SOFT : v < 5 ? RED : INK, "center"));
      line(rowY(i) + 62, i === 2 ? 3 : 1);
    });
    text("Lời phê", 130, 915, font(29, 650));
    lines.forEach((s, i) => text(s, 130, 985 + i * 64, hand(50), RED));
    text("Điểm trung bình các bình luận có nhắc tới từng môn, thang 10.", 130, H - 165, font(23), SOFT);
    text("khanhnlenguyen.github.io/vietnamese-absa-language-apps", 130, H - 125, font(23), SOFT);
    k.toBlob((b) => {
      const url = URL.createObjectURL(b);
      el("a", { href: url, download: `hoc-ba-${a.name.toLowerCase().replace(/[^a-z0-9]+/g, "-")}.png` }).click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      $("status").textContent = "Đã tải ảnh về máy.";
    }, "image/png");
  });

  const want = new URLSearchParams(location.hash.slice(1)).get("app");
  if (APPS[want]) current = want;
  draw(0);
  let wait, wide = innerWidth;
  addEventListener("resize", () => { if (innerWidth === wide) return; wide = innerWidth; clearTimeout(wait); wait = setTimeout(() => draw(0), 150); });
})();
