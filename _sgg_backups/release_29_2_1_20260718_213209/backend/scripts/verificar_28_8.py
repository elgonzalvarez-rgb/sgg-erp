from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = {
    "KPI ejecutivo": ("app/modules/commercial_experience/service.py", "def executive_report"),
    "exportación CSV": ("app/modules/commercial_experience/api.py", "executive-report/export.csv"),
    "exportación PDF": ("app/modules/commercial_experience/api.py", "executive-report/export.pdf"),
    "planes preventivos": ("app/modules/commercial_experience/service.py", "def preventive_plans"),
    "visita preventiva": ("app/modules/commercial_experience/service.py", "def complete_preventive_visit"),
    "migración 28.8": ("scripts/migrar_28_8.py", "ix_vehiculos_proxima_visita"),
}


def main():
    missing = []
    for label, (relative, needle) in CHECKS.items():
        path = ROOT / relative
        if not path.exists() or needle not in path.read_text(encoding="utf-8"):
            missing.append(label)
    if missing:
        raise SystemExit("Faltan controles 28.8: " + ", ".join(missing))
    print("Verificacion 28.8 correcta: KPIs, exportaciones y preventivos disponibles.")


if __name__ == "__main__":
    main()
