from app.config.settings import Settings


def test_database_url_uses_psycopg_driver():
    config = Settings(
        DB_HOST="db",
        DB_PORT=5432,
        DB_NAME="sgg_test",
        DB_USER="postgres",
        DB_PASSWORD="secret",
    )
    assert config.database_url == "postgresql+psycopg://postgres:secret@db:5432/sgg_test"
