# Todo API (Flask + PostgreSQL/Neon)

Basit bir görev takip backend API'si.
- Flask ile REST API
- Neon (PostgreSQL) veritabanı
- SQLAlchemy ORM
- Auth: Register + Login (JWT token üretir)
- Tasks: CRUD + done + filtre

## Kurulum
```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt