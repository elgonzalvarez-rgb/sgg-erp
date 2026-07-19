import AppRouter from "./router/AppRouter";
import ConnectivityStatus from "./pwa/ConnectivityStatus";
import PWAInstallPrompt from "./pwa/PWAInstallPrompt";

export default function App() {
  return (
    <>
      <ConnectivityStatus />
      <AppRouter />
      <PWAInstallPrompt />
    </>
  );
}
