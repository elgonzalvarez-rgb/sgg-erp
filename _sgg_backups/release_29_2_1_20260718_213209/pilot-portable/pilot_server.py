import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
DIST = ROOT / "frontend-react" / "dist"

if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from main import app as backend_app  # noqa: E402


class SPAStaticFiles(StaticFiles):
    async def get_response(self, path, scope):
        try:
            return await super().get_response(path, scope)
        except StarletteHTTPException as exc:
            if exc.status_code == 404:
                return FileResponse(DIST / "index.html")
            raise


app = FastAPI(title="SGG Pilot Portable")
app.mount("/api", backend_app)
app.mount("/", SPAStaticFiles(directory=DIST, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    if not (DIST / "index.html").exists():
        raise SystemExit("No existe frontend-react\\dist\\index.html. Ejecuta el instalador.")

    uvicorn.run(app, host="127.0.0.1", port=4173, log_level="info")
