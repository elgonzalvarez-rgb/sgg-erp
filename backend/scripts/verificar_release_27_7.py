from pathlib import Path
import json
import re


BACKEND = Path(__file__).resolve().parents[1]
PROJECT = BACKEND.parent
FRONTEND = PROJECT / "frontend-react"


def require(path: Path) -> str:
    if not path.is_file():
        raise AssertionError(f"Falta archivo: {path.relative_to(PROJECT)}")
    return path.read_text(encoding="utf-8")


def main() -> None:
    manifest_path = FRONTEND / "public" / "manifest.webmanifest"
    manifest = json.loads(require(manifest_path))
    assert manifest.get("display") == "standalone", "La PWA no está configurada como standalone"
    assert manifest.get("id") == "/", "El manifiesto no posee id estable"
    assert {192, 512}.issubset({int(icon["sizes"].split("x")[0]) for icon in manifest["icons"]})

    app = require(FRONTEND / "src" / "App.jsx")
    assert "PWAInstallPrompt" in app, "El aviso de instalación no está conectado"
    assert "ConnectivityStatus" in app, "El estado de conectividad no está conectado"

    nav = require(FRONTEND / "src" / "components" / "layouts" / "MobileBottomNav.jsx")
    assert "/notificaciones" not in nav and "/perfil" not in nav, "El menú móvil conserva rutas inexistentes"
    for route in ("/operacion-integral", "/recepcion", "/agenda", "/mi-operacion"):
        assert route in nav, f"Falta ruta móvil: {route}"

    worker = require(FRONTEND / "public" / "sw.js")
    assert '"/api"' in worker and '"/auth"' in worker, "El service worker no excluye datos sensibles"
    assert "sgg-pwa-27-7" in worker, "Versión de caché incorrecta"

    settings = require(BACKEND / "app" / "config" / "settings.py")
    assert re.search(r'APP_VERSION:\s*str\s*=\s*"2\.1\.7"', settings), "Versión backend incorrecta"

    print("OK: estabilización y aplicación móvil PWA 27.7 verificadas.")


if __name__ == "__main__":
    main()
