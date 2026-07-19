from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = {
    "rentabilidad": ("app/modules/commercial_experience/service.py", "def profitability"),
    "costos auditados": ("app/modules/commercial_experience/service.py", "COSTOS_REALES_ACTUALIZADOS"),
    "token temporal": ("app/modules/commercial_experience/api.py", "customer_portal"),
    "portal público": ("app/modules/commercial_experience/api.py", "/portal/public/{token}"),
    "migración acumulativa": ("scripts/migrar_28_6.py", "costo_mano_obra_real"),
}


def main():
    missing = []
    for label, (relative, text) in CHECKS.items():
        path = ROOT / relative
        if not path.exists() or text not in path.read_text(encoding="utf-8"):
            missing.append(label)
    if missing:
        raise SystemExit("Faltan controles 28.6: " + ", ".join(missing))
    print("Verificacion 28.6 correcta: rentabilidad y portal cliente disponibles.")


if __name__ == "__main__":
    main()
