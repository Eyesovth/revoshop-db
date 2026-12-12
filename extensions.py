# extensions.py
# db dibikin di sini, bukan di app.py,
# biar models.py dan routes nggak perlu import dari app.py (nggak ada circular import).
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()