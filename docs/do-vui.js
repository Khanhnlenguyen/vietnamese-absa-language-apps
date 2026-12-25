(function () {
  "use strict";
  const { $, el, svg, num, stroke, write, copy } = UI;
  const Q = globalThis.QUIZ, model = ABSA.load(globalThis.ABSA_WEIGHTS), ROUND = 10;
  const POINT = (g, s) => Math.max(0, 2 - Math.abs(g - s)), GAIN = ["Trật, 0 điểm", "Lệch một sao, 1 điểm", "Trúng, 2 điểm"];
  const STAR = "M24 4C26 12 28 16 30 18C36 18 41 18 45 19C40 24 36 26 33 29C35 35 37 40 38 45C32 42 28 39 24 36C19 39 15 42 10 45C12 39 13 34 15 29C11 26 6 22 3 19C8 18 13 18 18 18C20 14 22 9 24 4Z";
  const star = () => svg("svg", { viewBox: "0 0 48 48", "aria-hidden": "true" }, svg("path", { d: STAR }));
  const mark = (p) => num(p / 2, p % 2 ? 1 : 0);
  $("pool").textContent = num(Q.items.length, 0);
  $("ai-mean").textContent = num(Q.aiMean / 2);

  /* AI đoán ngay trên máy người chơi, cùng một mô hình với trang chấm điểm. */
  const guessOf = (text) => { const s = model.overall(text); return 1 + Q.cuts.filter((c) => s >= c).length; };

  /* Cùng một số đề thì ra cùng mười câu, để bạn bè thi được với nhau. */
  function deal(seed) {
    let s = seed >>> 0;
    const rand = () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const at = Q.items.map((_, i) => i);
    for (let i = 0; i < ROUND; i++) { const j = i + Math.floor(rand() * (at.length - i)); [at[i], at[j]] = [at[j], at[i]]; }
    return at.slice(0, ROUND).map((i) => Q.items[i]);
  }
  const now = new Date(), TODAY = now.getFullYear() * 10000 + (now.getMonth() + 1) * 100 + now.getDate();
  let seed, deck, step, log, box = $("quiz");

  function start(n) {
    seed = n; deck = deal(n); step = 0; log = [];
    try { history.replaceState(null, "", n === TODAY ? location.pathname : `#de=${n}`); } catch (_) { /* trang mở trong khung */ }
    ask();
  }
  const title = () => (seed === TODAY ? `Đề hôm nay, ${now.getDate()}/${now.getMonth() + 1}` : `Đề số ${seed}`);
  const total = (k) => log.reduce((s, r) => s + r[k], 0);

  function board(over) {
    const dots = el("div", { class: "dots10", role: "img", "aria-label": `Câu ${Math.min(step + 1, ROUND)} trên ${ROUND}` }, ...deck.map((_, i) => el("i", { class: i < log.length ? "p" + log[i].mine : i === step ? "now" : "" })));
    return el("div", { class: "score" }, el("strong", {}, title()), dots, ...(over ? [] : [el("span", {}, "Bạn", el("b", { class: "good" }, String(total("mine")))), el("span", {}, "AI", el("b", { class: "bad" }, String(total("ai"))))]));
  }

  function ask() {
    const [text, , app, month] = deck[step];
    const quote = el("blockquote", { id: "quote" }, text);
    const stars = el("div", { class: "stars", role: "group", "aria-label": "Chọn số sao" });
    const light = (n) => [...stars.children].forEach((b, i) => b.classList.toggle("lit", i < n));
    for (let n = 1; n <= 5; n++)
      stars.append(el("button", { type: "button", class: "star", "aria-label": `${n} sao`, onclick: () => reveal(n), onpointerenter: () => light(n), onfocus: () => light(n), onpointerleave: () => light(0), onblur: () => light(0) }, star(), el("span", { class: "small" }, String(n))));
    box.replaceChildren(board(),
      el("div", { class: "paper" }, el("p", { class: "small soft" }, `Câu ${step + 1}. Bình luận về ${Q.apps[app]}, tháng ${+month.slice(5)}/${month.slice(0, 4)}`), quote),
      stars, el("p", { class: "small soft", id: "ask", style: "background:var(--sheet);padding:0 8px" }, matchMedia("(hover:none)").matches ? "Người viết cho mấy sao? Chạm để đoán." : "Người viết cho mấy sao? Bấm vào sao hoặc phím từ 1 đến 5."));
  }

  const mini = (n) => el("span", { class: "mini", role: "img", "aria-label": `${n} sao` }, ...[1, 2, 3, 4, 5].map((i) => el("span", { class: i <= n ? "lit" : "", style: `animation-delay:${i * 80}ms` }, star())));

  function reveal(guess) {
    if (log.length > step) return;
    const [text, stars] = deck[step], ai = guessOf(text), mine = POINT(guess, stars), its = POINT(ai, stars);
    log.push({ text, stars, guess, aiGuess: ai, mine, ai: its });
    box.querySelector(".score").replaceWith(board());
    underline(text);
    const line = (who, n, gain, cls = "") => el("div", { class: "line " + cls }, el("span", {}, who), mini(n), el("span", { class: "gain " + (gain === null ? "" : gain ? "good" : "bad") }, gain === null ? "" : GAIN[gain]));
    const next = el("button", { type: "button", class: "btn main", onclick: () => { step++; step < ROUND ? ask() : finish(); } }, step + 1 < ROUND ? "Câu tiếp theo" : "Xem kết quả");
    box.querySelector(".stars").replaceWith(el("div", { class: "verdict", role: "status" }, line("Người viết cho", stars, null, "truth"), line("Bạn đoán", guess, mine), line("AI đoán", ai, its)));
    $("ask").replaceWith(el("div", { class: "tools" }, next));
    next.focus({ preventScroll: true });
  }

  /* Gạch chân những từ khiến AI đoán như vậy. */
  function underline(text) {
    const said = model.predict(text).aspects.map((a, i) => (a.mentioned ? i : -1)).filter((i) => i >= 0), use = said.length ? said : [1];
    const parts = use.map((i) => model.explain(text, i)), words = model.segment(text);
    const effect = words.map((_, w) => parts.reduce((s, p) => s + p[w], 0) / use.length), top = Math.max(0.12, ...effect.map(Math.abs));
    /* Giữ nguyên câu gốc: chỉ gạch chân những từ tìm lại được trong câu. */
    const raw = text.normalize("NFC").split(/(\s+)/), out = [];
    let at = 0, wait = 0;
    for (const piece of raw) {
      const n = piece.trim() ? model.segment(piece).length : 0;
      if (!n) { out.push(piece); continue; }
      const e = effect.slice(at, at + n).reduce((s, x) => (Math.abs(x) > Math.abs(s) ? x : s), 0), strength = Math.min(1, Math.abs(e) / top);
      at += n;
      const w = el("span", { class: "word" }, piece);
      if (strength >= 0.3) { w.append(stroke(e > 0 ? "good" : "bad", piece.length, strength, wait)); wait += 90; }
      out.push(w);
    }
    $("quote").classList.add("fresh");
    $("quote").replaceChildren(...out);
    $("quote").after(el("p", { class: "small soft" }, "Nét xanh là từ làm AI đoán cao lên, nét đỏ là từ làm AI đoán thấp xuống."));
  }

  function finish() {
    const me = total("mine"), ai = total("ai"), diff = me - ai;
    let best = me;
    try { best = Math.max(me, +localStorage.getItem("do-vui") || 0); localStorage.setItem("do-vui", best); } catch (_) { /* trình duyệt chặn lưu trữ */ }
    const say = diff > 0 ? "Bạn đọc ý người viết giỏi hơn AI." : diff < 0 ? "Lần này AI nhỉnh hơn. Làm đề khác để gỡ nhé." : "Hòa. Hai bên hiểu người viết như nhau.";
    const note = el("p", { class: "remark" }), status = el("span", { class: "small soft", role: "status" });
    const link = () => location.href.split("#")[0] + `#de=${seed}`;
    const again = el("button", { type: "button", class: "btn main", onclick: () => start(100 + Math.floor(Math.random() * 9900)) }, "Làm đề khác");
    box.replaceChildren(board(true),
      el("div", { class: "final" }, el("div", {}, el("b", {}, "Bạn"), el("span", { class: "big " + (me >= 10 ? "good" : "bad") }, mark(me)), el("span", { class: "small soft" }, `${me} trên 20 điểm, trúng ${log.filter((r) => r.mine === 2).length} câu`)),
        el("div", {}, el("b", {}, "AI"), el("span", { class: "big " + (ai >= 10 ? "good" : "bad") }, mark(ai)), el("span", { class: "small soft" }, `${ai} trên 20 điểm, trúng ${log.filter((r) => r.ai === 2).length} câu`))),
      el("div", { class: "paper" }, note, el("p", { class: "small soft" }, `Điểm cao nhất của bạn trên máy này: ${mark(best)}.`)),
      el("div", { class: "tools" }, again,
        el("button", { type: "button", class: "btn", onclick: () => copy(`Đoán số sao, ${title().toLowerCase()}: tôi được ${mark(me)} điểm, AI được ${mark(ai)}. Bạn thử xem: ${link()}`, status, "Đã chép. Dán gửi bạn bè để thi cùng đề.") }, "Rủ bạn làm cùng đề"), status),
      el("details", { class: "review" }, el("summary", { style: "padding:10px 12px" }, "Xem lại mười câu"), el("div", { class: "scroll", tabindex: 0, role: "region", "aria-label": "Các câu đã làm" }, el("table", {},
        el("thead", {}, el("tr", {}, el("th", {}, "Bình luận"), el("th", { class: "n" }, "Người viết"), el("th", { class: "n" }, "Bạn"), el("th", { class: "n" }, "AI"))),
        el("tbody", {}, ...log.map((r) => el("tr", {}, el("td", { class: "c" }, r.text), el("td", { class: "n" }, String(r.stars)), el("td", { class: "n" }, String(r.guess)), el("td", { class: "n" }, String(r.aiGuess)))))))));
    write(note, say, 300);
    again.focus({ preventScroll: true });
  }

  addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.altKey || e.metaKey || !/^[1-5]$/.test(e.key) || !box.querySelector(".stars")) return;
    reveal(+e.key);
  });
  const given = () => +new URLSearchParams(location.hash.slice(1)).get("de");
  addEventListener("hashchange", () => { if (given() && given() !== seed) start(given()); });
  start(given() || TODAY);
})();
