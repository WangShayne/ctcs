import os
from pathlib import Path

SQLITE_URL = 'sqlite:///./storage/test_app.db'

os.environ.setdefault('TEST_DATABASE_URL', SQLITE_URL)
os.environ.setdefault('DATABASE_URL', SQLITE_URL)
Path('storage').mkdir(exist_ok=True)
