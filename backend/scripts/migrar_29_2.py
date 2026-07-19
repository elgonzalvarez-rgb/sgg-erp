import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database.database import engine
from sqlalchemy import text

DDL = """
CREATE TABLE IF NOT EXISTS customer_portal_access (
 id SERIAL PRIMARY KEY, cliente_id INTEGER NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
 token_hash VARCHAR(64) NOT NULL UNIQUE, active BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, last_access_at TIMESTAMP, revoked_at TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_customer_portal_access_client ON customer_portal_access(cliente_id, active);
CREATE TABLE IF NOT EXISTS customer_communications (
 id SERIAL PRIMARY KEY, cliente_id INTEGER NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
 channel VARCHAR(20) NOT NULL, event VARCHAR(80) NOT NULL, message TEXT NOT NULL,
 reference_type VARCHAR(50), reference_id INTEGER, created_by_id INTEGER REFERENCES usuarios(id),
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_customer_communications_client ON customer_communications(cliente_id, created_at);
CREATE TABLE IF NOT EXISTS portal_acceptances (
 id SERIAL PRIMARY KEY, cliente_id INTEGER NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
 quote_id INTEGER NOT NULL REFERENCES cotizaciones(id) ON DELETE CASCADE,
 decision VARCHAR(20) NOT NULL, customer_name VARCHAR(150) NOT NULL, comment TEXT,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""
def main():
    with engine.begin() as connection:
        connection.execute(text(DDL))
    print("Migración 29.1 + 29.2 aplicada: portal permanente, comunicaciones y aceptación digital.")


if __name__ == "__main__":
    main()
