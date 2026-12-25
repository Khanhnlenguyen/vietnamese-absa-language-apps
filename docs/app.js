(function () {
  "use strict";
  const { $, el, svg, num, pct, hint, segment, saveCSV, digit, stroke, write, TERM } = UI;
  const S = globalThis.ABSA_STATS, model = ABSA.load(globalThis.ABSA_WEIGHTS);
  const ASPECTS = ["Lesson_Quality", "App_Performance", "Cost"];
  const VI = S.aspectVi;
  const WORD = ["", "Rất tệ", "Tệ", "Bình thường", "Tốt", "Rất tốt"];
  const COLOR = ["", "--bad", "--bad-2", "--mid", "--good-2", "--good"];
  const tone = (s) => (s <= 2 ? "bad" : s >= 4 ? "good" : "");
  /* ---- chấm một câu ---- */
  const SAMPLES = [
    ["Khen bài, chê giá", "Bài học rất hay, phát âm dễ hiểu nhưng gói pro đắt quá, quảng cáo liên tục"],
    ["App bị lỗi", "App lag kinh khủng, cứ vào là bị văng ra, sửa lỗi đi"],
    ["Teencode", "app xịn vcl, hc từ vựng dễ nhớ, ko tốn tiền lun 😍"],
    ["Lấp lửng", "cũng tạm, học được vài từ rồi chán"],
  ];
  const TOPICS = globalThis.TOPICS || {}, topicsOf = ABSA.topicRules(TOPICS);
  let chosen = 0, picked = false, cut = new Set(), actual = "";
  const input = $("text"), lastMark = {};
  function setText(text, note = "") {
    input.value = text; picked = false; cut = new Set(); actual = note;
    grade();
  }
  SAMPLES.forEach(([name, text]) => $("samples").append(el("button", { class: "btn small", type: "button", onclick: () => setText(text) }, name)));

  /* Bốc một bình luận thật. Kho câu chỉ được tải khi cần. */
  let store;
  const loadStore = () => (store ||= new Promise((ok, fail) => document.head.append(el("script", { src: "quiz.js", onload: () => ok(globalThis.QUIZ), onerror: fail }))));
  $("samples").append(el("button", { class: "btn small", type: "button", onclick: async () => {
    try {
      const Q = await loadStore(), [text, stars, app] = Q.items[Math.floor(Math.random() * Q.items.length)];
      setText(text, `Bình luận thật về ${Q.apps[app]}. Người viết cho ${stars} sao.`);
    } catch (_) { store = undefined; $("actual").textContent = "Chưa tải được kho bình luận. Kiểm tra mạng rồi thử lại."; }
  } }, "Bốc một câu thật"));

  function dist(p) {
    const sum = 1 - p[0] || 1, box = el("div", { class: "dist", role: "img" });
    box.setAttribute("aria-label", [1, 2, 3, 4, 5].map((k) => `điểm ${k}: ${pct(p[k] / sum, 0)}`).join(", "));
    for (let k = 1; k <= 5; k++)
      box.append(hint(el("i", { style: `flex:${p[k] / sum};background:var(${COLOR[k]})` }), `Điểm ${k} (${WORD[k].toLowerCase()}): ${pct(p[k] / sum, 0)}`));
    return box;
  }

  function grade() {
    const text = input.value, res = model.predict(text, cut), box = $("grade");
    if (!picked) chosen = Math.max(0, res.aspects.findIndex((a) => a.mentioned));
    const head = el("header", {}, el("div", {}, "Điểm"), el("div", {}, "Nhận xét"));
    const rows = res.aspects.map((a, i) => {
      const fresh = lastMark[a.name] !== (a.mentioned ? a.score : 0);
      lastMark[a.name] = a.mentioned ? a.score : 0;
      const mark = a.mentioned
        ? el("div", { class: `mark ${tone(a.score)}${fresh ? " fresh" : ""}`, role: "img", "aria-label": `${a.score} điểm` }, digit(a.score, i * 180))
        : el("div", { class: "mark none", role: "img", "aria-label": a.maybe ? "không chắc" : "không có điểm" }, a.maybe ? "?" : "–");
      const note = el("div", { class: "note" }, el("b", {}, VI[a.name]));
      if (a.mentioned) note.append(el("span", { class: "hand " + tone(a.score) }, WORD[a.score]), dist(a.proba));
      else if (a.maybe) note.append(el("span", { class: "small soft" }, `Có thể nhắc tới, nghiêng về ${a.score} điểm`), dist(a.proba));
      else note.append(el("span", { class: "small soft" }, "Không nhắc tới"));
      return el("button", { class: "row", type: "button", "aria-pressed": String(i === chosen), onclick: () => { chosen = i; picked = true; grade(); } }, mark, note);
    });
    const foot = $("remark-row") || el("footer", { id: "remark-row" }, el("b", { class: "small" }, "Lời phê"), el("p", { id: "remark", class: "remark", "aria-live": "polite" }));
    box.replaceChildren(head, ...rows, foot);
    const complaint = res.aspects.some((a) => a.mentioned && a.score <= 2), kept = cut.size ? model.segment(text).filter((_, i) => !cut.has(i)).map((w) => w.join(" ")).join(" ") : text;
    const topics = complaint ? topicsOf(kept).sort((a, b) => TOPICS[b].mean - TOPICS[a].mean) : [];
    write($("remark"), remark(res, topics), 250);
    $("actual").textContent = actual;
    underline(text, res);
    changes(text, res);
    common(topics);
  }

  /* Lời phê ghép từ điểm số và chủ đề, không có phần nào do mô hình ngôn ngữ viết. */
  const list = (xs) => (xs.length < 2 ? xs.join("") : xs.slice(0, -1).join(", ") + " và " + xs.at(-1));
  const upper = (s) => s[0].toUpperCase() + s.slice(1);
  function remark(res, topics) {
    if (!res.known) return "Chưa có bài để chấm.";
    const said = res.aspects.filter((a) => a.mentioned), pick = (f) => list(said.filter((a) => f(a.score)).map((a) => VI[a.name].toLowerCase()));
    if (!said.length) return "Câu này chưa nói rõ khen hay chê phần nào. Viết cụ thể hơn nhé.";
    const top = pick((s) => s === 5), good = pick((s) => s === 4), mid = pick((s) => s === 3), bad = pick((s) => s === 2), worst = pick((s) => s === 1);
    const why = topics.length ? `, nhất là chuyện ${list(topics.slice(0, 2).map((t) => TERM[t]))}` : "", out = [];
    if (top) out.push(`${upper(top)} rất đáng khen.`);
    if (good) out.push(`${upper(good)} khá tốt, cố gắng phát huy.`);
    if (mid) out.push(`${upper(mid)} tạm được.`);
    if (worst) out.push(`${upper(worst)} phải sửa ngay${why}.`);
    if (bad) out.push(`${upper(bad)} còn yếu${worst ? "" : why}.`);
    return out.join(" ");
  }

  let drawn = "";
  function underline(text, res) {
    const out = $("marked"), a = res.aspects[chosen];
    $("marked-title").textContent = "Từ ảnh hưởng đến điểm: " + VI[a.name].toLowerCase();
    if (!model.segment(text).length) return out.replaceChildren(el("span", { class: "soft" }, "Chưa có câu nào để phân tích."));
    const words = model.segment(text), effect = a.mentioned ? model.explain(text, chosen, cut) : words.map(() => 0);
    const top = Math.max(0.12, ...effect.map(Math.abs)), state = `${text}|${chosen}`, again = drawn === state;
    drawn = state;
    out.classList.toggle("fresh", !again);
    out.replaceChildren();
    let wait = 0;
    words.forEach((w, i) => {
      const e = effect[i], strength = Math.abs(e) / top, off = cut.has(i);
      const shown = w.join(" ").replace("emosmile", ":)").replace("emosad", ":(");
      const b = el("button", { type: "button", class: "word" + (off ? " off" : ""), "aria-pressed": String(off), "aria-label": `Gạch bỏ ${shown}`, onclick: () => { off ? cut.delete(i) : cut.add(i); picked = true; grade(); $("marked").querySelectorAll(".word")[i].focus(); } }, shown);
      if (off) b.append(stroke("cut", shown.length, 1));
      else if (strength >= 0.18) {
        b.append(stroke(e > 0 ? "good" : "bad", shown.length, strength, wait));
        wait += 90;
        if (strength > 0.6) b.style.fontWeight = 600;
        hint(b, `Bỏ từ này thì điểm ${e > 0 ? "giảm" : "tăng"} khoảng ${num(Math.abs(e), 2)}`);
      }
      out.append(b, " ");
    });
    if (!a.mentioned) out.append(el("p", { class: "small soft", style: "line-height:1.5" }, `Câu này không nhắc tới ${VI[a.name].toLowerCase()}.`));
  }

  /* So điểm trước và sau khi gạch bớt từ. */
  function changes(text, now) {
    const box = $("changes");
    if (!cut.size) return box.replaceChildren(el("span", {}, "Bấm vào một từ để gạch bỏ và xem điểm đổi ra sao."));
    const before = model.predict(text).aspects, words = model.segment(text), level = (a) => (a.mentioned ? a.score : 0);
    const gone = [...cut].sort((a, b) => a - b).map((i) => `“${words[i].join(" ")}”`);
    const moved = now.aspects.map((a, i) => [VI[a.name].toLowerCase(), before[i], a]).filter(([, p, q]) => level(p) !== level(q)).map(([n, p, q]) =>
      !q.mentioned ? `${n} không còn được nhắc tới` : !p.mentioned ? `${n} được chấm ${q.score} điểm` : `${n} từ ${p.score} ${q.score > p.score ? "lên" : "xuống"} ${q.score} điểm`);
    const same = `điểm giữ nguyên, ${VI[before[chosen].name].toLowerCase()} chỉ nhích từ ${num(before[chosen].expected, 2)} thành ${num(now.aspects[chosen].expected, 2)}`;
    box.replaceChildren(el("span", {}, `Bỏ ${list(gone)}: ${moved.length ? moved.join(", ") : same}.`), " ", el("button", { type: "button", class: "link", onclick: () => { cut = new Set(); grade(); } }, "Khôi phục câu"));
  }

  /* Câu chê này nói về chuyện gì, và chuyện đó có phổ biến không. */
  function common(topics) {
    $("common").replaceChildren(...topics.map((k) => {
      const t = TOPICS[k];
      return el("li", {}, el("b", {}, t.label), `: có trong ${pct(t.mean, 0)} lời chê của một app trung bình, nhiều nhất ở `, el("a", { href: `dai-quan-sat.html#app=${t.top}&topic=${k}` }, t.topName), ` (${pct(t.topShare, 0)}).`);
    }));
    $("common-box").hidden = !topics.length;
  }

  $("stroke-legend").append(el("span", {}, el("i", { class: "key" }, stroke("good", 3, 1)), "kéo điểm lên"), el("span", {}, el("i", { class: "key" }, stroke("bad", 3, 1)), "kéo điểm xuống"));
  let timer;
  input.addEventListener("input", () => { clearTimeout(timer); picked = false; cut = new Set(); actual = ""; timer = setTimeout(grade, 120); });
  setText(SAMPLES[0][1]);

  /* ---- chấm nhiều câu ---- */
  $("many").value = SAMPLES.slice(1).map((s) => s[1]).join("\n");
  let last = [];

  function parseCSV(src) {
    const rows = [[]];
    let cell = "", quoted = false;
    for (let i = 0; i < src.length; i++) {
      const c = src[i];
      if (quoted) {
        if (c === '"' && src[i + 1] === '"') { cell += '"'; i++; }
        else if (c === '"') quoted = false;
        else cell += c;
      } else if (c === '"' && cell === "") quoted = true;
      else if (c === ",") { rows.at(-1).push(cell); cell = ""; }
      else if (c === "\n") { rows.at(-1).push(cell.replace(/\r$/, "")); cell = ""; rows.push([]); }
      else cell += c;
    }
    rows.at(-1).push(cell);
    return rows.filter((r) => r.some((c) => c.trim()));
  }

  /* Cột bình luận là cột có nhiều chữ nhất. */
  function commentsFrom(rows) {
    const width = Math.max(...rows.map((r) => r.length)), body = rows.length > 1 ? rows.slice(1) : rows;
    let best = 0, most = -1;
    for (let c = 0; c < width; c++) {
      const letters = body.slice(0, 300).reduce((n, r) => n + ((r[c] || "").match(/[\p{L}\s]/gu) || []).length, 0);
      if (letters > most) { most = letters; best = c; }
    }
    return { name: rows[0][best], list: body.map((r) => (r[best] || "").trim()).filter(Boolean) };
  }

  function run(list, prefix = "") {
    const cut = list.slice(0, 20000);
    last = cut.map((text) => {
      const res = model.predict(text).aspects, bad = res.some((a) => a.mentioned && a.score <= 2);
      return { text, res, bad, topics: bad ? topicsOf(text) : [] };
    });
    $("save").disabled = !last.length;
    if (!last.length) {
      $("status").textContent = "Chưa có bình luận nào. Nhập ít nhất một dòng.";
      $("summary").replaceChildren(); $("results").replaceChildren();
      return;
    }
    $("status").textContent = `${prefix}Đã chấm ${num(last.length, 0)} bình luận` + (list.length > cut.length ? `, bỏ qua ${num(list.length - cut.length, 0)} dòng vượt giới hạn.` : ".");
    const rows = ASPECTS.map((a, i) => {
      const n = [0, 0, 0, 0, 0, 0];
      last.forEach((r) => n[r.res[i].mentioned ? r.res[i].score : 0]++);
      return stacked(VI[a], n);
    });
    const bad = last.filter((r) => r.bad).length, count = {};
    last.forEach((r) => r.topics.forEach((t) => (count[t] = (count[t] || 0) + 1)));
    const top = Object.entries(count).sort((a, b) => b[1] - a[1]).slice(0, 6);
    $("summary").replaceChildren(el("div", { class: "bars" }, ...rows), top.length
      ? el("div", { class: "stack", style: "margin-top:26px" }, el("h3", {}, `${num(bad, 0)} câu có lời chê, hay nói về`), el("div", { class: "plot red" }, ...top.map(([t, n]) => hbar(TOPICS[t].label, n / bad, 1, false, `${TOPICS[t].label}: ${num(n, 0)} trong ${num(bad, 0)} câu chê`))))
      : "");
    const body = last.slice(0, 100).map((r) =>
      el("tr", {}, el("td", { class: "c" }, r.text), ...r.res.map((a) => el("td", { class: "n" }, a.mentioned ? el("span", { class: "pill " + tone(a.score) }, String(a.score)) : "–")))
    );
    $("results").replaceChildren(
      el("table", {}, el("thead", {}, el("tr", {}, el("th", {}, "Bình luận"), ...ASPECTS.map((a) => el("th", { class: "n" }, VI[a])))), el("tbody", {}, ...body)),
      last.length > 100 ? el("p", { class: "small soft" }, "Bảng hiện 100 dòng đầu. Tệp CSV có đầy đủ kết quả.") : ""
    );
  }
  $("run").addEventListener("click", () => run($("many").value.split("\n").map((s) => s.trim()).filter(Boolean)));
  $("open").addEventListener("click", () => $("file").click());
  $("file").addEventListener("change", async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    const src = (await f.text()).replace(/^\uFEFF/, "");
    if (/\.csv$/i.test(f.name)) {
      const rows = parseCSV(src);
      if (!rows.length) { $("status").textContent = `Tệp ${f.name} không có dữ liệu.`; return; }
      const got = commentsFrom(rows);
      run(got.list, `Đọc cột "${got.name}" của ${f.name}. `);
    } else run(src.split("\n").map((s) => s.trim()).filter(Boolean));
    e.target.value = "";
  });
  $("save").addEventListener("click", () => {
    const q = (s) => `"${String(s).replace(/^([=+\-@\t])/, "'$1").replace(/"/g, '""')}"`;
    const lines = [["Binh_luan", ...ASPECTS, "Chu_de_che"].join(","), ...last.map((r) => [q(r.text), ...r.res.map((a) => (a.mentioned ? a.score : -1)), q(r.topics.map((t) => TOPICS[t].label).join("; "))].join(","))];
    saveCSV("ket_qua_cham_diem.csv", lines);
  });

  /* ---- dữ liệu ---- */
  function stacked(name, n) {
    const said = n.slice(1).reduce((a, b) => a + b, 0), all = said + n[0];
    const parts = [["Tệ", n[1] + n[2], "--bad", "var(--page)"], ["Bình thường", n[3], "--mid", "var(--on-mid)"], ["Tốt", n[4] + n[5], "--good", "var(--page)"]];
    const track = el("div", { class: "track" });
    parts.forEach(([label, v, c, ink]) => {
      if (!v) return;
      const p = v / said;
      track.append(hint(el("span", { style: `flex:${p};background:var(${c});color:${ink}` }, p > 0.07 ? pct(p, 0) : ""), `${name}, ${label.toLowerCase()}: ${num(v, 0)} bình luận (${pct(p)})`));
    });
    if (!said) track.append(el("span", { class: "soft", style: "place-items:center start" }, "Không bình luận nào nhắc tới"));
    return el("div", { class: "bar" }, el("div", {}, name), track, el("div", { class: "end" }, `${pct(said / all, 0)} nhắc tới`));
  }
  function drawAspect(a) {
    $("apps-title").textContent = `Đánh giá về ${VI[a].toLowerCase()} theo từng app`;
    const good = (n) => (n[4] + n[5]) / (n.slice(1).reduce((x, y) => x + y, 0) || 1);
    const apps = Object.keys(S.apps).sort((x, y) => good(S.counts[y][a]) - good(S.counts[x][a]));
    $("apps").replaceChildren(...apps.map((k) => stacked(S.apps[k], S.counts[k][a])));
    for (const side of ["neg", "pos"]) {
      const list = S.terms[a][side], max = Math.max(...list.map((t) => t[2]));
      $(side).replaceChildren(...list.map(([t, n, p]) =>
        hint(el("div", { class: "term" }, el("span", {}, t), el("i", { style: `width:${(p / max) * 100}%;background:var(${side === "neg" ? "--bad" : "--good"})` }), el("b", {}, pct(p, p < 0.1 ? 1 : 0))), `"${t}" có trong ${num(n, 0)} bình luận`)
      ));
    }
  }
  $("total").textContent = num(S.total, 0);
  segment($("aspects"), ASPECTS.map((a) => [a, VI[a]]), drawAspect);

  /* ---- mô hình ---- */
  const NAMES = { Majority: "Luôn đoán lớp đông nhất", LogReg: "Logistic Regression", LinearSVM: "Linear SVM", Student: "Bản chưng cất (trên web)" };
  const METRICS = {
    macro_f1_3: ["F1 theo 3 mức", "Trung bình F1 của ba nhóm tệ, bình thường và tốt. Chỉ số này không bị nhóm khen, vốn chiếm đa số, che lấp."],
    acc3: ["Đúng 3 mức", "Tỷ lệ xếp đúng vào ba nhóm tệ, bình thường và tốt. Luôn đoán khen cũng đã đúng phần lớn, nên cần đọc kèm F1."],
    acc5: ["Đúng 5 mức", "Tỷ lệ đoán đúng chính xác từng điểm từ 1 đến 5."],
  };
  const runs = Object.entries(S.runs);
  function hbar(name, v, max, dim, text) {
    return hint(el("div", { class: "hbar" + (dim ? " dim" : "") }, el("div", {}, name), el("div", { class: "area" }, el("i", { style: `width:calc((100% - 62px) * ${v / max})` }), el("b", {}, pct(v)))), text);
  }
  segment($("metrics"), Object.entries(METRICS).map(([k, v]) => [k, v[0]]), (k) => {
    const sorted = [...runs].sort((x, y) => y[1].overall[k] - x[1].overall[k]);
    $("models").replaceChildren(...sorted.map(([n, r]) => hbar(NAMES[n] || n, r.overall[k], 1, n === "Majority", `${NAMES[n] || n}: ${pct(r.overall[k])}`)));
    $("metric-note").textContent = METRICS[k][1];
  });
  const byF1 = [...runs].sort((x, y) => y[1].overall.macro_f1_3 - x[1].overall.macro_f1_3);
  $("model-table").replaceChildren(
    el("table", {}, el("thead", {}, el("tr", {}, el("th", {}, "Mô hình"), ...["F1 3 mức", "Đúng 3 mức", "Đúng 5 mức", "F1 5 mức", "Lệch tối đa 1 điểm", "Sai lệch TB"].map((h) => el("th", { class: "n" }, h)))),
      el("tbody", {}, ...byF1.map(([n, { overall: o }]) => el("tr", {}, el("td", {}, NAMES[n] || n), ...[pct(o.macro_f1_3), pct(o.acc3), pct(o.acc5), pct(o.macro_f1_5), pct(o.within_1), num(o.mae, 2)].map((t) => el("td", { class: "n" }, t))))))
  );

  /* ---- mô hình sai ở đâu ---- */
  const E = S.errors;
  $("near").textContent = pct(E.wrong.off_by_one, 0);
  $("flip").textContent = pct(E.wrong.flipped);
  $("slices").replaceChildren(...Object.entries(E.slices).map(([name, r]) =>
    hbar(name, r.acc3, 1, false, `${name}: đúng ${pct(r.acc3)}, khoảng tin cậy 95% từ ${pct(r.ci95[0])} đến ${pct(r.ci95[1])}, đo trên ${num(r.texts, 0)} nội dung`)));
  $("ece").textContent = num(E.calibration.Student.ece * 100) + " điểm phần trăm";
  $("ece-big").textContent = num(E.calibration.ViSoBERT.ece * 100);
  (function calibration() {
    const W = 460, H = 330, L = 46, B = 44, x = (v) => L + ((v - 0.2) / 0.8) * (W - L - 16), y = (v) => H - B - ((v - 0.2) / 0.8) * (H - B - 14);
    const g = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", role: "img", "aria-label": "Mức chắc chắn của mô hình so với tỷ lệ đúng thật: " + E.calibration.Student.bins.map(([c, r]) => `chắc ${pct(c, 0)} thì đúng ${pct(r, 0)}`).join(", ") });
    for (const v of [0.2, 0.4, 0.6, 0.8, 1])
      g.append(svg("line", { x1: L, x2: W - 16, y1: y(v), y2: y(v), class: "grid" }), svg("text", { x: L - 8, y: y(v) + 4, class: "tick", "text-anchor": "end" }, pct(v, 0)), svg("text", { x: x(v), y: H - B + 20, class: "tick", "text-anchor": v === 1 ? "end" : "middle" }, pct(v, 0)));
    g.append(svg("line", { x1: x(0.2), y1: y(0.2), x2: x(1), y2: y(1), class: "mark-line" }), svg("text", { x: (L + W - 16) / 2, y: H - 6, class: "tick", "text-anchor": "middle" }, "Mô hình chắc bao nhiêu"), svg("text", { x: L + 8, y: y(1) + 20, class: "tick" }, "Đúng bao nhiêu"));
    E.calibration.Student.bins.forEach(([c, r, share]) => g.append(hint(svg("circle", { cx: x(c), cy: y(r), r: 5 + 22 * Math.sqrt(share), class: "dot1", "fill-opacity": 0.85 }), `Khi chắc khoảng ${pct(c, 0)}, mô hình đúng ${pct(r, 0)}. Nhóm này chiếm ${pct(share, 0)} số dự đoán`)));
    $("calibration").replaceChildren(g);
  })();

  const A = S.audit;
  $("audit").replaceChildren(
    hbar("SVM bản đầu, cách chia cũ", A.original.acc, 1, true, "15.108 mẫu kiểm tra, phần lớn đã có trong tập huấn luyện"),
    hbar("SVM bản đầu, câu mới", A.unseen_aug_train.acc, 1, true, "Cùng cách làm, chỉ kiểm tra trên câu chưa từng thấy"),
    hbar("Đặc trưng mới, câu mới", A.unseen_new_pipeline.acc, 1, false, "Logistic Regression với đặc trưng mới, kiểm tra trên cùng tập câu mới")
  );
  $("leak").textContent = pct(A.original.seen_in_train_clean, 0);
  $("agree").textContent = pct(A.label_agreement.overall.agreement, 0);
  $("ntest").textContent = num(S.nTest, 0);
  $("ntexts").textContent = num(S.nTexts, 0);
})();
