import sys
from pathlib import Path
from sqlalchemy import text

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from app.database.database import engine

def main():
    with engine.begin() as c:
        c.execute(text("""CREATE TABLE IF NOT EXISTS security_sessions (
          id SERIAL PRIMARY KEY, session_id VARCHAR(64) UNIQUE NOT NULL,
          user_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
          refresh_hash VARCHAR(64) UNIQUE NOT NULL, user_agent VARCHAR(300),
          ip_address VARCHAR(64), expires_at TIMESTAMPTZ NOT NULL,
          revoked BOOLEAN NOT NULL DEFAULT FALSE, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
          last_used_at TIMESTAMPTZ)"""))
        c.execute(text("CREATE INDEX IF NOT EXISTS ix_security_sessions_user_id ON security_sessions(user_id)"))
        c.execute(text("CREATE INDEX IF NOT EXISTS ix_security_sessions_session_id ON security_sessions(session_id)"))
        c.execute(text("UPDATE security_sessions SET revoked=TRUE WHERE revoked=FALSE"))
    print("Migracion 28.2 aplicada: sesiones revocables y cierre de tokens anteriores.")

if __name__=="__main__": main()
