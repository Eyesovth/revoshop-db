# RevoShop Database

Database PostgreSQL buat toko online RevoShop. Ini Checkpoint 1 dari modul Backend Development, jadi isinya baru rancangan database.

## Isi repo

| File | Isinya |
|------|--------|
| `schema.sql` | Bikin semua tabel |
| `seed.sql` | Ngisi data contoh |
| `queries.sql` | Contoh query |

Screenshot ERD, database, dan versi PostgreSQL ada di file yang aku upload di assignment Learning Hub.

## Tabelnya

- **users**: akun pelanggan
- **categories**: kategori produk
- **products**: barang yang dijual, tiap produk masuk satu kategori
- **orders**: pesanan, tiap pesanan punya satu user
- **order_items**: isi tiap pesanan, yang nyambungin `orders` sama `products`

## Kenapa desainnya gini

- **Semua id pakai UUID**, biar nggak bisa ditebak. Kalau id nggak diisi, PostgreSQL bikin otomatis pakai `gen_random_uuid()`.
- **Nama kolom pakai snake_case**, dan foreign key pakai pola `namatabel_id` (contohnya `user_id`), jadi gampang diliat nyambung ke tabel mana.

## Cara setup di desktop

Butuh PostgreSQL versi 13 ke atas (pgAdmin udah ikut kepasang).

1. Clone repo ini:

   ```bash
   git clone https://github.com/Eyesovth/revoshop-db.git
   ```

2. Di pgAdmin, klik kanan **Databases → Create → Database...**, isi `revoshop_db`, terus **Save**.
3. Klik `revoshop_db`, buka **Tools → Query Tool**.
4. Buka `schema.sql`, tekan **F5**. Terus buka `seed.sql`, tekan **F5** lagi.
5. Buka `queries.sql`, blok satu query, terus tekan **F5**. Jalanin satu-satu.

Kalau muncul `NOTICE: table ... does not exist, skipping` waktu jalanin `schema.sql`, itu bukan error. Kalau mau ngulang dari awal, jalanin lagi `schema.sql` terus `seed.sql`.

## Cek datanya

```sql
SELECT 'users' AS tabel, COUNT(*) FROM users
UNION ALL SELECT 'categories', COUNT(*) FROM categories
UNION ALL SELECT 'products', COUNT(*) FROM products
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'order_items', COUNT(*) FROM order_items;
```

Hasilnya harusnya ada: users 6, categories 3, products 8, orders 6, order_items 10.
