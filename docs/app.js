(function () {
  "use strict";
  const { $, el, svg, num, pct, hint, segment, saveCSV } = UI;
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
  let chosen = 0, picked = false;
  const input = $("text");
  SAMPLES.forEach(([name, text]) =>
    $("samples").append(el("button", { class: "btn small", type: "button", onclick: () => { input.value = text; picked = false; grade(); } }, name))
  );

  function dist(p) {
    const sum = 1 - p[0] || 1, box = el("div", { class: "dist", role: "img" });
    box.setAttribute("aria-label", [1, 2, 3, 4, 5].map((k) => `điểm ${k}: ${pct(p[k] / sum, 0)}`).join(", "));
    for (let k = 1; k <= 5; k++)
      box.append(hint(el("i", { style: `flex:${p[k] / sum};background:var(${COLOR[k]})` }), `Điểm ${k} (${WORD[k].toLowerCase()}): ${pct(p[k] / sum, 0)}`));
    return box;
  }

  function grade() {
    const text = input.value, res = model.predict(text), box = $("grade");
    if (!picked) chosen = Math.max(0, res.aspects.findIndex((a) => a.mentioned));
    box.replaceChildren(el("header", {}, el("div", {}, "Điểm"), el("div", {}, "Nhận xét")));
    res.aspects.forEach((a, i) => {
      const mark = a.mentioned
        ? el("div", { class: "mark " + tone(a.score) }, String(a.score))
        : el("div", { class: "mark none", "aria-label": "không nhắc tới" }, "–");
      const note = el("div", { class: "note" }, el("b", {}, VI[a.name]));
      if (a.mentioned) note.append(el("span", { class: "hand " + tone(a.score) }, WORD[a.score]), dist(a.proba));
      else note.append(el("span", { class: "small soft" }, "Không nhắc tới"));
      box.append(el("button", { class: "row", type: "button", "aria-pressed": String(i === chosen), onclick: () => { chosen = i; picked = true; grade(); } }, mark, note));
    });
    box.append(el("footer", { class: "small soft" }, res.known ? "Dải màu là mức chắc chắn cho từng điểm từ 1 đến 5. Bấm vào một dòng để xem từ nào quyết định điểm đó." : "Nhập bình luận để chấm điểm."));
    underline(text, res);
  }

  function underline(text, res) {
    const out = $("marked"), a = res.aspects[chosen];
    $("marked-title").textContent = "Từ ảnh hưởng đến điểm: " + VI[a.name].toLowerCase();
    if (!res.known) return out.replaceChildren(el("span", { class: "soft" }, "Chưa có câu nào để phân tích."));
    if (!a.mentioned) return out.replaceChildren(el("span", { class: "soft" }, `Câu này không nhắc tới ${VI[a.name].toLowerCase()}.`));
    const words = model.segment(text), effect = model.explain(text, chosen);
    const top = Math.max(0.12, ...effect.map(Math.abs));
    out.replaceChildren();
    words.forEach((w, i) => {
      const e = effect[i], share = Math.round((Math.abs(e) / top) * 100);
      const shown = w.join(" ").replace("emosmile", ":)").replace("emosad", ":(");
      const s = el("span", {}, shown);
      if (share >= 18) {
        s.style.borderColor = `color-mix(in srgb, var(${e > 0 ? "--good" : "--bad"}) ${share}%, transparent)`;
        if (share > 60) s.style.fontWeight = 600;
        hint(s, `Bỏ từ này thì điểm ${e > 0 ? "giảm" : "tăng"} khoảng ${num(Math.abs(e), 2)}`);
      }
      out.append(s, " ");
    });
  }
  let timer;
  input.addEventListener("input", () => { clearTimeout(timer); picked = false; timer = setTimeout(grade, 120); });
  input.value = SAMPLES[0][1];
  grade();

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
    last = cut.map((text) => ({ text, res: model.predict(text).aspects }));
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
    $("summary").replaceChildren(el("div", { class: "bars" }, ...rows));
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
    const lines = [["Binh_luan", ...ASPECTS].join(","), ...last.map((r) => [q(r.text), ...r.res.map((a) => (a.mentioned ? a.score : -1))].join(","))];
    saveCSV("ket_qua_cham_diem.csv", lines);
  });

  /* ---- dữ liệu ---- */
  function stacked(name, n) {
    const said = n.slice(1).reduce((a, b) => a + b, 0), all = said + n[0];
    const parts = [["Tệ", n[1] + n[2], "--bad", "var(--page)"], ["Bình thường", n[3], "--mid", "var(--ink)"], ["Tốt", n[4] + n[5], "--good", "var(--page)"]];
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
