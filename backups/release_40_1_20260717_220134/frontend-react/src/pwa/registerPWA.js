export function registerSGGPWA() {
  if (!("serviceWorker" in navigator)) return;
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch((error) => {
      console.warn("SGG PWA: no fue posible registrar el service worker", error);
    });
  });
}
