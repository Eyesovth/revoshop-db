# config.py
# Semua pengaturan aplikasi dikumpulin di sini.
# Semua yang rahasia (alamat database, secret key) diambil dari file .env,
# jadi nggak ketulis di kode dan nggak ikut ke GitHub.
import os
from dotenv import load_dotenv

load_dotenv()  # baca isi file .env


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # kunci rahasia Flask (dipakai buat session/cookie, nanti juga buat token login)
    SECRET_KEY = os.getenv("SECRET_KEY")

    # debug mode: isi .env "1" atau "true" buat nyalain, selain itu mati
    DEBUG = os.getenv("FLASK_DEBUG", "0").lower() in ("1", "true")

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError("DATABASE_URL belum diisi. Bikin file .env dulu (contohnya ada di .env.example).")
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY belum diisi. Tambahin di file .env (contohnya ada di .env.example).")