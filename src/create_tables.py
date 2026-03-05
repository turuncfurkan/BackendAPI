from .db import engine, Base
from . import models  # User modeli yuklensin diye

Base.metadata.create_all(bind=engine)
print("Tables created.")