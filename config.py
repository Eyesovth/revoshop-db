# config.py
# Semua pengaturan aplikasi dikumpulin di sini.
# Alamat database diambil dari file .env, jadi password nggak ketulis di kode.
import os
from dotenv import load_dotenv

load_dotenv()  # baca isi file .env


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError("DATABASE_URL belum diisi. Bikin file .env dulu (contohnya ada di .env.example).")