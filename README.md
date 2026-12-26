# RevoShop

Backend PostgreSQL + Flask buat toko online RevoShop. Lewat API ini, user bisa daftar dan login, admin bisa ngatur produk dan kategori, dan pelanggan bisa bikin pesanan yang isinya beberapa produk sekaligus.

Repo ini dikerjain bertahap sesuai checkpoint di modul Backend Development:

- **Checkpoint 1**: rancangan database (file SQL-nya sekarang ada di `database/checkpoint1/`)
- **Checkpoint 2**: aplikasi Flask yang nyambung ke database itu, lengkap sama model SQLAlchemy dan migrasi
- **Checkpoint 3**: REST API lengkap (CRUD products, categories, orders, register, login) dengan validasi, error handling, dan test pytest

Screenshot ERD, Postman, pgAdmin, dan hasil pytest ada di file yang aku upload di assignment Learning Hub.

## Fitur

- CRUD lengkap buat products, categories, dan orders
- Many-to-many orders <-> products lewat tabel `order_items` (quantity + harga waktu beli)
- Validasi input: data salah atau kurang dibalas `400`, data nggak ketemu `404`, data bentrok `409`
- Error handling pakai `try/except` + `rollback`
- DELETE product diblok kalau produknya masih ada di order
- DELETE category diblok kalau masih punya produk
- Password di-hash, login pakai `check_password_hash`
- Semua config rahasia (database URL, secret key, debug mode) di `.env`
- Test otomatis pakai pytest buat Category CRUD (happy path + error case tiap endpoint)

## Teknologi

Flask, SQLAlchemy, Flask-Migrate, PostgreSQL, pgAdmin, pytest, python-dotenv

## Isi repo

| File / folder | Isinya |
|------|--------|
| `app.py` | Titik awal aplikasi: bikin app, sambungin database, daftarin route |
| `config.py` | Pengaturan aplikasi, database URL, secret key, dan debug mode diambil dari `.env` |
| `extensions.py` | Tempat `db` (SQLAlchemy) dan `migrate` (Flask-Migrate) dibikin |
| `models.py` | Model User, Category, Product, Order, sama tabel penghubung `order_items` |
| `routes/products.py` | CRUD produk (DELETE diblok kalau produk masih ada di order) |
| `routes/categories.py` | CRUD kategori (DELETE diblok kalau masih punya produk) |
| `routes/orders.py` | Bikin, lihat, ubah status, dan hapus order |
| `routes/users.py` | Register dan ambil data user |
| `routes/auth.py` | Login |
| `seed.py` | Ngisi data contoh ke database |
| `test/conftest.py` | Persiapan test: app Flask mode testing + client |
| `test/test_categories.py` | Test pytest buat Category CRUD |
| `pytest.ini` | Pengaturan pytest |
| `migrations/` | Riwayat migrasi database |
| `database/checkpoint1/` | File SQL dari Checkpoint 1 (arsip) |
| `.env.example` | Contoh isi file `.env` |

## Tabelnya

- **users**: akun pelanggan
- **categories**: kategori produk
- **products**: barang yang dijual, tiap produk masuk satu kategori
- **orders**: pesanan, tiap pesanan punya satu user
- **order_items**: isi tiap pesanan, yang nyambungin `orders` sama `products` (many-to-many)

## Kenapa desainnya gini

- **Semua id pakai UUID**, biar nggak bisa ditebak. Kalau id nggak diisi, PostgreSQL bikin otomatis pakai `gen_random_uuid()`.
- **Nama kolom pakai snake_case**, dan foreign key pakai pola `namatabel_id` (contohnya `user_id`), jadi gampang diliat nyambung ke tabel mana.
- **`order_items` dibikin pakai `db.Table()`**, primary key-nya gabungan `order_id` + `product_id`, jadi satu produk cuma bisa muncul sekali di satu pesanan. `quantity` sama `unit_price` tetap disimpen, biar harga waktu beli tetap kecatat walaupun harga produk nanti berubah.
- **Harga di order diambil dari database**, bukan dari client, jadi client nggak bisa ngatur harga sendiri. `total_amount` juga dihitung di server.
- **Kolom `role` default-nya `customer`**, jadi waktu kolom ini ditambahin lewat migrasi, user yang udah ada otomatis keisi dan nggak ada data yang rusak.
- **Password di-hash di server** sebelum disimpen. Yang masuk database cuma hasil hash-nya, dan `password_hash` nggak pernah dikirim balik di response.
- **Pesan error login sama** buat email nggak terdaftar dan password salah, biar orang nggak bisa nebak email mana yang terdaftar.

## Yang berubah dari Checkpoint 1

- **users**: `full_name` diganti `username`, terus ditambahin `password_hash`. Kolom `role` ditambahin lewat migrasi terpisah.
- **order_items**: kolom `id` dihapus, diganti primary key gabungan `order_id` + `product_id`.
- **Semua tabel sekarang dibikin lewat migrasi** (`flask db upgrade`), bukan jalanin `schema.sql` manual lagi.
- Aturan `CHECK` dari Checkpoint 1 (harga > 0, stok >= 0, status order) tetap dibawa ke model.

## Riwayat migrasi

1. `initial tables`: bikin users, categories, products, orders
2. `add order_items association table`: bikin order_items
3. `add role column to users`: nambahin kolom role ke users

## Cara setup di desktop

Butuh Python 3 dan PostgreSQL versi 13 ke atas (pgAdmin udah ikut kepasang).

1. Clone repo ini, terus masuk ke foldernya:

   ```bash
   git clone https://github.com/Eyesovth/revoshop-db.git
   cd revoshop-db
   ```

2. Bikin virtual environment dan install package:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

   Kalau pakai Git Bash: `source venv/Scripts/activate`.

3. Copy `.env.example` jadi `.env`, terus isi:
   - `DATABASE_URL`: ganti `PASSWORD_KAMU` pakai password PostgreSQL kamu
   - `SECRET_KEY`: teks acak panjang, bisa dibikin pakai `python -c "import secrets; print(secrets.token_hex(32))"`
   - `FLASK_DEBUG`: `1` buat development, `0` buat mati
4. Di pgAdmin, klik kanan **Databases → Create → Database...**, isi `revoshop_db`, terus **Save**.
5. Bikin semua tabel lewat migrasi, terus isi data contohnya:

   ```bash
   flask db upgrade
   python seed.py
   ```

6. Jalanin aplikasinya:

   ```bash
   flask run
   ```

   Buka `http://127.0.0.1:5000`. Kalau muncul `"database": "connected"`, berarti udah nyambung.

Semua user dari data contoh pakai password `password123`.

## Cara jalanin test

Pastikan database udah diisi pakai `python seed.py` (test-nya pakai kategori **Buku** dari data contoh), terus jalanin:

```bash
pytest -v
```

Hasilnya harus **10 passed**. Test-nya ngecek semua endpoint Category:

| Endpoint | Happy path | Error case |
|------|------|------|
| GET `/categories` | 200 + list | |
| GET `/categories/<id>` | 200 + data Buku sama produknya | 404 kalau id nggak ada |
| POST `/categories` | 201 + ada `id` | 400 kalau `name` kosong |
| PUT `/categories/<id>` | 200 + nama berubah | 404 kalau id nggak ada |
| DELETE `/categories/<id>` | 200, terus GET-nya jadi 404 | 404 kalau id nggak ada, 409 kalau masih punya produk |

Kategori yang dibikin waktu test pakai nama acak dan langsung dihapus lagi, jadi data contoh nggak keganggu.

## Endpoint

| Modul | Method | URL | Fungsinya |
|------|------|------|------|
| - | GET | `/` | Cek aplikasi dan koneksi database |
| User | POST | `/users` (juga `/users/register`) | Daftar user baru |
| User | GET | `/users/<id>` | Ambil satu user |
| Auth | POST | `/auth/login` | Login |
| Product | GET | `/products` | Semua produk |
| Product | POST | `/products` | Tambah produk |
| Product | GET | `/products/<id>` | Satu produk |
| Product | PUT | `/products/<id>` | Ubah produk |
| Product | DELETE | `/products/<id>` | Hapus produk (diblok kalau masih ada di order) |
| Category | GET | `/categories` | Semua kategori |
| Category | POST | `/categories` | Tambah kategori |
| Category | GET | `/categories/<id>` | Satu kategori + produknya |
| Category | PUT | `/categories/<id>` | Ubah nama kategori |
| Category | DELETE | `/categories/<id>` | Hapus kategori (diblok kalau masih punya produk) |
| Order | POST | `/orders` | Bikin order |
| Order | GET | `/orders?user_id=<id>` | Semua order milik satu user |
| Order | GET | `/orders/<id>` | Satu order + item + detail produk |
| Order | PUT | `/orders/<id>` | Ubah status order |
| Order | DELETE | `/orders/<id>` | Hapus order |

Semua id pakai format UUID.

### Contoh body

Register:

```json
{
  "username": "budi",
  "email": "budi@example.com",
  "password": "rahasia123"
}
```

Login:

```json
{
  "email": "hesa@example.com",
  "password": "password123"
}
```

Tambah produk:

```json
{
  "name": "Sneakers Sport Premium",
  "price": 350000,
  "stock_quantity": 25,
  "category_id": "3074e359-4e94-4554-81be-7d3099a45fd5"
}
```

Bikin order (harga diambil otomatis dari database):

```json
{
  "user_id": "d855d88c-2892-4564-b06d-950ee94603a2",
  "items": [
    {"product_id": "43242ec6-d1be-40ce-ae05-bde77186302c", "quantity": 2},
    {"product_id": "14a8f6ce-fefb-4378-8bc5-90be21db621b", "quantity": 1}
  ]
}
```

Ubah status order:

```json
{
  "status": "paid"
}
```

Status yang boleh: `pending`, `paid`, `shipped`, `delivered`, `cancelled`.

## Cek datanya

```sql
SELECT 'users' AS tabel, COUNT(*) FROM users
UNION ALL SELECT 'categories', COUNT(*) FROM categories
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items;
```

Setelah `python seed.py`, hasilnya harusnya ada: users 6, categories 3, products 8, orders 6, order_items 10 (users bisa lebih kalau udah nyoba register).

## File Checkpoint 1

Folder `database/checkpoint1/` isinya file SQL dari Checkpoint 1 (`schema.sql`, `seed.sql`, `queries.sql`). Sengaja nggak diubah, biar tetap jadi arsip aslinya.

- Database sekarang dibikin lewat migrasi, jadi **nggak perlu** jalanin `schema.sql` sama `seed.sql` lagi.
- `queries.sql` masih bisa dipakai buat latihan, tapi query nomor 3, 4, dan 5 masih pakai `full_name`. Kalau dijalanin di database hasil migrasi, ganti `full_name` jadi `username` dulu.