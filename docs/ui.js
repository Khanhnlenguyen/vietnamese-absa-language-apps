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

  /* Lưu sẵn trang để dùng được khi mất mạng. */
  if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});
  root.UI = { $, el, svg, num, pct, hint, place, hide, segment, saveCSV };
})(globalThis);
