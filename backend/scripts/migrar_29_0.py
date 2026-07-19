import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database.database import engine
from sqlalchemy import text

DDL = """
CREATE TABLE IF NOT EXISTS commercial_subscriptions (
 id SERIAL PRIMARY KEY, plan_code VARCHAR(30) NOT NULL DEFAULT 'PROFESIONAL',
 status VARCHAR(20) NOT NULL DEFAULT 'ACTIVO', company_name VARCHAR(180),
 contract_number VARCHAR(80), activated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
 expires_at DATE, max_users INTEGER NOT NULL DEFAULT 10,
 price_monthly_clp INTEGER NOT NULL DEFAULT 79900,
 created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO commercial_subscriptions(plan_code,status,max_users,price_monthly_clp)
SELECT 'PROFESIONAL','ACTIVO',10,79900
WHERE NOT EXISTS (SELECT 1 FROM commercial_subscriptions);
CREATE INDEX IF NOT EXISTS ix_commercial_subscriptions_status ON commercial_subscriptions(status);
"""

def main():
    with engine.begin() as connection:
        connection.execute(text(DDL))
    print("Migración 28.9 + 29.0 aplicada: planes, contrato, capacidad y preparación Pro RC.")


if __name__ == "__main__":
    main()
