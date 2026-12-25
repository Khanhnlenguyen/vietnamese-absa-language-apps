/* Mạng trước, bộ nhớ sau: luôn lấy bản mới khi có mạng, và vẫn mở được khi mất mạng. */
const CACHE = "absa-6";
const FILES = [
  "./", "index.html", "dai-quan-sat.html", "hoc-ba.html", "do-vui.html", "404.html", "style.css", "ui.js", "model.js", "app.js", "dai-quan-sat.js", "co-may.js", "hoc-ba.js", "do-vui.js",
  "weights.js", "stats.js", "observatory.js", "topics.js", "quiz.js", "manifest.webmanifest", "icons/icon.svg",
  "fonts/lexend-latin-wght-normal.woff2", "fonts/lexend-vietnamese-wght-normal.woff2",
  "fonts/patrick-hand-latin-400-normal.woff2", "fonts/patrick-hand-vietnamese-400-normal.woff2",
];
self.addEventListener("install", (e) => e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener("activate", (e) =>
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()))
);
self.addEventListener("fetch", (e) => {
  const { request } = e;
  if (request.method !== "GET" || new URL(request.url).origin !== location.origin) return;
  e.respondWith(
    fetch(request)
      .then((r) => {
        if (r.ok && !new URL(request.url).search) {
          const copy = r.clone();
          e.waitUntil(caches.open(CACHE).then((c) => c.put(request, copy)));
        }
        return r;
      })
      .catch(async () => (await caches.match(request, { ignoreSearch: true })) || (request.mode === "navigate" ? caches.match("404.html") : Response.error()))
  );
});
