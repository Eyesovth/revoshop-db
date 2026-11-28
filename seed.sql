
-- === RevoShop Database - Sample Data ===
-- Isi data contoh ke semua tabel.

-- Jalanin SETELAH schema.sql.
-- Urutan isi: tabel induk dulu (users, categories),
-- baru tabel yang nyambung ke situ (products, orders, order_items).

-- UUID di sini pakai generator + sesuaiin manual biar relasi antar tabel bisa disambungin.
-- =======================================



-- # add users (6 orang)


INSERT INTO users (id, full_name, email, created_at) VALUES
    ('d855d88c-2892-4564-b06d-950ee94603a2', 'Hesa',   'hesa@example.com',   '2026-09-02 10:15:00'),  -- user: Hesa
    ('37202570-038b-4d78-9a62-20a8d96b90ad', 'Alvian', 'alvian@example.com', '2026-09-05 14:20:00'),  -- user: Alvian
    ('890a1b57-6bd6-4126-8d52-a607d6bf39ed', 'Jek',    'jek@example.com',    '2026-09-11 09:05:00'),  -- user: Jek
    ('d496cc29-939b-4030-b7ce-dbcb3f9b802a', 'Sam',    'sam@example.com',    '2026-09-20 19:40:00'),  -- user: Sam
    ('fd648cd2-b42c-4680-a71a-fd0f670e3d08', 'Dji',    'dji@example.com',    '2026-10-01 08:30:00'),  -- user: Dji
    ('db3f9ceb-a33f-406a-9f67-919393718981', 'Amanda', 'amanda@example.com', '2026-11-03 20:25:00');  -- user: Amanda



-- # add categories (3 kategori)

INSERT INTO categories (id, name) VALUES
    ('5e810f7f-de3a-4a1f-9604-c0ae26e61263', 'Elektronik'),  
    ('3074e359-4e94-4554-81be-7d3099a45fd5', 'Fashion'),     
    ('a176bb02-b82b-4c27-9b92-155c0567bee9', 'Buku');        



-- # add products (8 produk)


INSERT INTO products (id, category_id, name, price, stock_quantity) VALUES
    ('2ad9670d-a128-4318-bf90-4281166eda70', '5e810f7f-de3a-4a1f-9604-c0ae26e61263', 'Mouse Wireless',                   189000,  45),  -- Elektronik
    ('529aabef-d3af-44ca-bb34-c40f13e16188', '5e810f7f-de3a-4a1f-9604-c0ae26e61263', 'Keyboard Mechanical',              450000,  20),  -- Elektronik
    ('a7de46c0-f539-4fa0-80e9-b36927d09612', '5e810f7f-de3a-4a1f-9604-c0ae26e61263', 'Earphone Bluetooth',               349000,  30),  -- Elektronik
    ('43242ec6-d1be-40ce-ae05-bde77186302c', '3074e359-4e94-4554-81be-7d3099a45fd5', 'Kaos Polos',                        75000, 120),  -- Fashion
    ('14a8f6ce-fefb-4378-8bc5-90be21db621b', '3074e359-4e94-4554-81be-7d3099a45fd5', 'Kemeja Flanel',                    165000,  40),  -- Fashion
    ('10a95b6c-2be6-409d-9295-8f9083cf72e3', '3074e359-4e94-4554-81be-7d3099a45fd5', 'Sneakers Canvas',                  279000,  18),  -- Fashion
    ('d0eeeb83-36c6-49da-be6a-0ca844b09e02', 'a176bb02-b82b-4c27-9b92-155c0567bee9', 'Buku Atomic Habits',                98000,  60),  -- Buku
    ('093f3e01-9959-4127-9e6e-8d8f8b5f6af4', 'a176bb02-b82b-4c27-9b92-155c0567bee9', 'Buku Belajar Python untuk Pemula', 125000,  35);  -- Buku



-- # add orders (6 pesanan)
-- total_amount = jumlah (quantity x unit_price) dari item-item-nya.

INSERT INTO orders (id, user_id, status, total_amount, ordered_at) VALUES
    ('64c975be-5c69-447b-bedf-a3e0bd40aea6', 'd855d88c-2892-4564-b06d-950ee94603a2', 'delivered', 385000, '2026-10-03 13:22:00'),  -- order 1: Hesa
    ('fbea0b0a-1f1e-401d-a7fe-f68708f3dd63', '37202570-038b-4d78-9a62-20a8d96b90ad', 'delivered', 390000, '2026-10-07 09:48:00'),  -- order 2: Alvian
    ('dfba7ea6-64e3-4b05-b373-7e6f4514ad65', '890a1b57-6bd6-4126-8d52-a607d6bf39ed', 'shipped',   349000, '2026-10-18 20:05:00'),  -- order 3: Jek
    ('18150abd-69e4-4c4a-acc4-a7337718b26f', 'd496cc29-939b-4030-b7ce-dbcb3f9b802a', 'paid',      354000, '2026-11-04 08:40:00'),  -- order 4: Sam
    ('9ef1cf15-a17c-4e76-81fc-6d5ba15e0e5c', 'fd648cd2-b42c-4680-a71a-fd0f670e3d08', 'pending',   450000, '2026-11-14 10:03:00'),  -- order 5: Dji
    ('7e7c44bb-9254-493d-92df-72259882978f', 'd855d88c-2892-4564-b06d-950ee94603a2', 'cancelled', 263000, '2026-11-20 21:16:00');  -- order 6: Hesa



-- # add order_items (10 item)
-- id-nya nggak ditulis, jadi postgres nya bikin UUID otomatis.

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
    ('64c975be-5c69-447b-bedf-a3e0bd40aea6', '2ad9670d-a128-4318-bf90-4281166eda70', 1, 189000),
    ('64c975be-5c69-447b-bedf-a3e0bd40aea6', 'd0eeeb83-36c6-49da-be6a-0ca844b09e02', 2,  98000),
    ('fbea0b0a-1f1e-401d-a7fe-f68708f3dd63', '43242ec6-d1be-40ce-ae05-bde77186302c', 3,  75000),
    ('fbea0b0a-1f1e-401d-a7fe-f68708f3dd63', '14a8f6ce-fefb-4378-8bc5-90be21db621b', 1, 165000),
    ('dfba7ea6-64e3-4b05-b373-7e6f4514ad65', 'a7de46c0-f539-4fa0-80e9-b36927d09612', 1, 349000),
    ('18150abd-69e4-4c4a-acc4-a7337718b26f', '10a95b6c-2be6-409d-9295-8f9083cf72e3', 1, 279000),
    ('18150abd-69e4-4c4a-acc4-a7337718b26f', '43242ec6-d1be-40ce-ae05-bde77186302c', 1,  75000),
    ('9ef1cf15-a17c-4e76-81fc-6d5ba15e0e5c', '529aabef-d3af-44ca-bb34-c40f13e16188', 1, 450000),
    ('7e7c44bb-9254-493d-92df-72259882978f', 'd0eeeb83-36c6-49da-be6a-0ca844b09e02', 1,  98000),
    ('7e7c44bb-9254-493d-92df-72259882978f', '14a8f6ce-fefb-4378-8bc5-90be21db621b', 1, 165000);
