from app.config.setting import Settings


def test_database_off_when_type_blank():
    assert Settings(DATABASE_TYPE="").DATABASE_TYPE is None
    assert Settings(DATABASE_TYPE=None).DATABASE_TYPE is None


def test_sqlite_memory_and_file_name():
    assert Settings(DATABASE_TYPE="sqlite", DATABASE_NAME=":memory:").ASYNC_DB_URI == "sqlite+aiosqlite:///:memory:"
    assert Settings(DATABASE_TYPE="sqlite", DATABASE_NAME="app").ASYNC_DB_URI == "sqlite+aiosqlite:///app.db"


def test_server_urls_encode_password():
    mysql = Settings(
        DATABASE_TYPE="mysql",
        DATABASE_USER="root",
        DATABASE_PASSWORD="p@ss",
        DATABASE_HOST="localhost",
        DATABASE_PORT=3306,
        DATABASE_NAME="app",
    )
    postgres = Settings(
        DATABASE_TYPE="postgres",
        DATABASE_USER="postgres",
        DATABASE_PASSWORD="p@ss",
        DATABASE_HOST="localhost",
        DATABASE_PORT=5432,
        DATABASE_NAME="app",
    )
    assert mysql.ASYNC_DB_URI == "mysql+aiomysql://root:p%40ss@localhost:3306/app?charset=utf8mb4"
    assert postgres.ASYNC_DB_URI == "postgresql+asyncpg://postgres:p%40ss@localhost:5432/app"
