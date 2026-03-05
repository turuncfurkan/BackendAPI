print("db_test CALISTI")

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

db_url = os.getenv("DATABASE_URL")
print("DATABASE_URL var mi:", bool(db_url))
if not db_url:
    raise RuntimeError("DATABASE_URL yok. .env dosyasini kontrol et.")

engine = create_engine(db_url, pool_pre_ping=True)

with engine.connect() as conn:
    result = conn.execute(text("SELECT 1")).scalar()
    print("DB OK ->", result)