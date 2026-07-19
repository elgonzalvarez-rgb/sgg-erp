const isLocalDevelopment =
  import.meta.env.DEV ||
  ["localhost", "127.0.0.1", "::1"].includes(window.location.hostname);

async function clearDevelopmentPWAState() {
  if ("serviceWorker" in navigator) {
    const registrations = await navigator.serviceWorker.getRegistrations();
    await Promise.all(registrations.map((registration) => registration.unregister()));
  }

  if ("caches" in window) {
    const cacheNames = await caches.keys();
    await Promise.all(
      cacheNames
        .filter((name) => name.startsWith("sgg-pwa-"))
        .map((name) => caches.delete(name)),
    );
  }
}

export function registerSGGPWA() {
  if (!("serviceWorker" in navigator)) return;

  if (isLocalDevelopment) {
    clearDevelopmentPWAState().catch((error) => {
      console.warn("SGG PWA: no fue posible limpiar el entorno de desarrollo", error);
    });
    return;
  }

  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch((error) => {
      console.warn("SGG PWA: no fue posible registrar el service worker", error);
    });
  });
}
