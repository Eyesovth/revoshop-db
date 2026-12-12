# RevoShop

Backend PostgreSQL + Flask buat toko online RevoShop. Repo ini dikerjain bertahap sesuai checkpoint di modul Backend Development:

- **Checkpoint 1**: rancangan database (file SQL-nya sekarang ada di `database/checkpoint1/`)
- **Checkpoint 2**: aplikasi Flask yang nyambung ke database itu, lengkap sama model SQLAlchemy dan migrasi

Screenshot ERD, Postman, dan pgAdmin ada di file yang aku upload di assignment Learning Hub.

## Isi repo

| File / folder | Isinya |
|------|--------|
| `app.py` | Titik awal aplikasi: bikin app, sambungin database, daftarin route |
| `config.py` | Pengaturan aplikasi, alamat database diambil dari `.env` |
| `extensions.py` | Tempat `db` (SQLAlchemy) dan `migrate` (Flask-Migrate) dibikin |
| `models.py` | Model User, Category, Product, Order, sama tabel penghubung `order_items` |
| `routes/products.py` | Route produk versi pemanasan (data hardcoded) |
| `routes/users.py` | Route register dan ambil data user |
| `seed.py` | Ngisi data contoh ke database |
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
- **Kolom `role` default-nya `customer`**, jadi waktu kolom ini ditambahin lewat migrasi, user yang udah ada otomatis keisi dan nggak ada data yang rusak.
- **Password di-hash di server** sebelum disimpen. Yang masuk database cuma hasil hash-nya, dan `password_hash` nggak pernah dikirim balik di response.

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

3. Copy `.env.example` jadi `.env`, terus ganti `PASSWORD_KAMU` pakai password PostgreSQL kamu.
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

## Endpoint

| Method | URL | Fungsinya |
|------|------|------|
| GET | `/` | Cek aplikasi dan koneksi database |
| GET | `/products` | Semua produk (hardcoded) |
| GET | `/products/<id>` | Satu produk (hardcoded), 404 kalau nggak ada |
| POST | `/users/register` | Daftar user baru |
| GET | `/users/<id>` | Ambil satu user (id format UUID), 404 kalau nggak ada |

Contoh body buat register:

```json
{
  "username": "budi",
  "email": "budi@example.com",
  "password": "rahasia123"
}
```

Kalau username atau email udah dipakai, balasannya `409`.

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