import os
import pathlib

BASE_DIR = pathlib.Path(__file__).parent.parent.resolve()
DB_DIR = os.path.join(BASE_DIR, 'database')
os.makedirs(DB_DIR, exist_ok=True)

class Config:
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(DB_DIR, 'infrastructure.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
