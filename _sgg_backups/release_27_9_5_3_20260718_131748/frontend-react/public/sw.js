const CACHE = "sgg-pwa-27-7-v1";
const APP_SHELL = ["/", "/manifest.webmanifest", "/offline.html"];
const NEVER_CACHE = ["/api", "/auth", "/docs", "/openapi", "/redoc"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(APP_SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return;
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) return;
  if (NEVER_CACHE.some((prefix) => url.pathname.startsWith(prefix))) return;
  if (url.hostname === "localhost" || url.hostname === "127.0.0.1" || url.pathname.startsWith("/@vite") || url.pathname.startsWith("/src/")) return;

  if (event.request.mode === "navigate") {
    event.respondWith(fetch(event.request).catch(() => caches.match("/").then((response) => response || caches.match("/offline.html"))));
    return;
  }

  if (!["style", "script", "image", "font"].includes(event.request.destination)) return;
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request).then((response) => {
      if (response.ok) caches.open(CACHE).then((cache) => cache.put(event.request, response.clone()));
      return response;
    })),
  );
});
