from pathlib import Path

root = Path(__file__).resolve().parents[1]
required = [
    "app/modules/commercial_experience/api.py",
    "app/modules/commercial_experience/service.py",
    "app/modules/system_health/service.py",
]
missing = [item for item in required if not (root / item).is_file()]
if missing:
    raise SystemExit("Faltan componentes 29.0: " + ", ".join(missing))
print("SGG 29.0 Pro RC: estructura de planes, capacidad y diagnóstico verificada.")
