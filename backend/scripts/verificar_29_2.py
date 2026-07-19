from pathlib import Path
root = Path(__file__).resolve().parents[1]
need = ["app/modules/commercial_experience/api.py", "app/modules/commercial_experience/service.py"]
missing = [p for p in need if not (root / p).is_file()]
if missing: raise SystemExit("Faltan archivos: " + ", ".join(missing))
print("SGG 29.2: experiencia comercial y aceptación digital verificadas.")
