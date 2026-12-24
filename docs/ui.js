/* Tiện ích dùng chung cho mọi trang. */
(function (root) {
  "use strict";
  const $ = (id) => document.getElementById(id);
  function fill(n, attrs, kids) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v === undefined || v === null) continue;
      if (k === "style") n.style.cssText = v;
      else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v);
    }
    n.append(...kids);
    return n;
  }
  const el = (tag, attrs = {}, ...kids) => fill(document.createElement(tag), attrs, kids);
  const svg = (tag, attrs = {}, ...kids) => fill(document.createElementNS("http://www.w3.org/2000/svg", tag), attrs, kids);
  const num = (x, d = 1) => x.toLocaleString("vi-VN", { minimumFractionDigits: d, maximumFractionDigits: d });
  const pct = (x, d = 1) => num(x * 100, d) + "%";

  /* Trên GitHub Pages, địa chỉ repo suy ra được từ địa chỉ trang. Ở nơi khác thì ẩn liên kết. */
  const owner = location.hostname.match(/^([\w-]+)\.github\.io$/);
  document.querySelectorAll("[data-repo]").forEach((a) =>
    owner ? (a.href = `https://github.com/${owner[1]}/${location.pathname.split("/")[1]}`) : a.remove()
  );

  /* Chú giải khi rê chuột, chạm hoặc dùng bàn phím. */
  const tip = $("tip");
  function place(text, x, y) {
    tip.textContent = text;
    tip.classList.add("on");
    tip.style.left = Math.max(8, Math.min(x + 14, innerWidth - tip.offsetWidth - 8)) + "px";
    tip.style.top = Math.max(8, y - tip.offsetHeight - 12) + "px";
  }
  const hide = () => tip.classList.remove("on");
  function hint(node, text) {
    const show = (e) => place(typeof text === "function" ? text() : text, e.clientX, e.clientY);
    node.addEventListener("pointermove", show);
    node.addEventListener("pointerdown", show);
    node.addEventListener("pointerleave", hide);
    return node;
  }

  /* Nhóm nút chọn một. */
  function segment(box, items, onpick, start = 0) {
    const btns = items.map(([key, label], i) =>
      el("button", { type: "button", "aria-pressed": String(i === start), onclick: () => { btns.forEach((b, j) => b.setAttribute("aria-pressed", String(i === j))); onpick(key); } }, label)
    );
    box.replaceChildren(...btns);
    onpick(items[start][0]);
  }
  /* Tải một chuỗi CSV về máy, có BOM để Excel đọc đúng tiếng Việt. */
  function saveCSV(name, lines) {
    const url = URL.createObjectURL(new Blob(["\uFEFF" + lines.join("\r\n")], { type: "text/csv" }));
    el("a", { href: url, download: name }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  /* ---- nét bút ---- */
  const still = matchMedia("(prefers-reduced-motion:reduce)").matches;
  const DIGIT = {
    1: ["M19 24C27 20 32 14 35 8C34 28 32 50 31 72"],
    2: ["M14 24C16 8 44 4 45 22C46 40 22 54 12 70C24 66 38 70 49 68"],
    3: ["M15 14C30 4 46 10 43 23C41 33 30 37 24 37C38 35 50 44 46 57C42 72 22 75 11 64"],
    4: ["M36 8C30 24 20 38 10 49C24 47 38 48 51 46", "M37 30C37 46 36 60 34 74"],
    5: ["M21 12C20 22 18 30 17 38C28 29 47 34 46 52C45 70 22 76 11 65", "M21 12C30 11 39 11 47 8"],
  };
  /* Chữ số viết tay, từng nét hiện ra như đang viết. */
  function digit(n, wait = 0) {
    const g = svg("svg", { viewBox: "0 0 60 80", class: "pen", "aria-hidden": "true" });
    DIGIT[n].forEach((d, i) => g.append(svg("path", { d, pathLength: 1, style: `animation-delay:${wait + i * 260}ms` })));
    return g;
  }
  /* Gạch chân: hai nét thẳng cho từ kéo lên, một nét lượn sóng cho từ kéo xuống. */
  function stroke(kind, chars, strength, wait = 0) {
    const W = Math.max(3, chars) * 9, g = svg("svg", { viewBox: `0 0 ${W} 10`, preserveAspectRatio: "none", class: "stroke " + kind, "aria-hidden": "true" });
    const paths = [];
    if (kind === "bad") {
      const k = Math.max(2, Math.round(W / 11)), step = W / k;
      let d = "M0 5";
      for (let i = 0; i < k; i++) d += `Q${((i + 0.5) * step).toFixed(1)} ${i % 2 ? 9.5 : 0.5} ${((i + 1) * step).toFixed(1)} 5`;
      paths.push(d);
    } else if (kind === "cut") paths.push(`M0 7C${W * 0.3} 1 ${W * 0.6} 9 ${W} 3`);
    else {
      paths.push(`M1 3.4C${W * 0.35} 1.8 ${W * 0.7} 3.8 ${W - 1} 2.6`);
      if (strength > 0.6) paths.push(`M3 8.4C${W * 0.4} 6.6 ${W * 0.7} 8.6 ${W - 3} 7.4`);
    }
    paths.forEach((d, i) => g.append(svg("path", { d, pathLength: 1, "stroke-width": (1.4 + 1.6 * strength).toFixed(1), opacity: (0.45 + 0.55 * strength).toFixed(2), style: `animation-delay:${wait + i * 160}ms` })));
    return g;
  }
  /* Lời viết tay, từng chữ hiện dần. */
  function write(node, text, wait = 0) {
    if (node.dataset.text === text) return;
    node.dataset.text = text;
    node.replaceChildren(...text.split(" ").flatMap((w, i) => [el("span", { class: "ink", style: `animation-delay:${wait + i * 45}ms` }, w), " "]));
  }
  /* Chạy một lần khi phần tử hiện ra trên màn hình. */
  function seen(node, fn, share = 0.35) {
    if (!("IntersectionObserver" in root)) return fn();
    const o = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { o.disconnect(); fn(); } }, { threshold: share });
    o.observe(node);
  }
  async function copy(text, status, done) {
    try { await navigator.clipboard.writeText(text); status.textContent = done; } catch (_) { status.textContent = text; }
  }
  /* Tên chủ đề khi đứng trong câu. */
  const TERM = { ads: "quảng cáo", price: "phải trả tiền", billing: "trừ tiền, hoàn tiền", limit: "giới hạn lượt học", bug: "lỗi và lag", account: "tài khoản", speech: "nhận giọng nói", update: "bản cập nhật", support: "chăm sóc khách hàng", notify: "nhắc học quá nhiều", content: "nội dung và chấm sai" };

  /* Lưu sẵn trang để dùng được khi mất mạng. */
  if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});
  root.UI = { $, el, svg, num, pct, hint, place, hide, segment, saveCSV, still, digit, stroke, write, seen, copy, TERM };
})(globalThis);
