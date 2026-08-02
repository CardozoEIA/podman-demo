import os
import time

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError

DB_USER = os.getenv("DB_USER", "podman_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "podman_pass")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "tasksdb")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def wait_for_db(retries: int = 10, delay: int = 3):
    for attempt in range(retries):
        try:
            conn = engine.connect()
            conn.close()
            print("Conexión a la base de datos exitosa.")
            return
        except OperationalError:
            print(f"BD no disponible aún, reintentando ({attempt + 1}/{retries})...")
            time.sleep(delay)
    raise RuntimeError("No se pudo conectar a la base de datos tras varios intentos.")