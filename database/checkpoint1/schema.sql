
-- === RevoShop Database - Schema ===
-- Bikin semua tabel RevoShop: users, categories, products, orders, order_items.

-- Semua id pakai UUID. Kalau id nggak diisi waktu INSERT,
-- PostgreSQL otomatis bikinin pakai gen_random_uuid().

-- Jalanin file ini di database revoshop_db.
-- Aman kalo dijalanin ulang: tabel lama dihapus dulu, baru dibikin lagi.
-- ==================================


-- # Hapus tabel lama (urutannya dari tabel "anak" ke tabel "induk")
DROP TABLE IF EXISTS order_items CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP TABLE IF EXISTS users CASCADE;



-- # users: data akun pelanggan


CREATE TABLE users (
    id          UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name   VARCHAR(100)    NOT NULL,
    email       VARCHAR(255)    NOT NULL UNIQUE,
    created_at  TIMESTAMP       NOT NULL DEFAULT NOW()
);



-- # categories: kategori produk

CREATE TABLE categories (
    id      UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    name    VARCHAR(100)    NOT NULL UNIQUE
);



-- # products: barang yang dijual, tiap produk masuk satu kategori

CREATE TABLE products (
    id              UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    category_id     UUID            NOT NULL REFERENCES categories(id),
    name            VARCHAR(255)    NOT NULL,
    price           NUMERIC(12, 2)  NOT NULL
                                    CONSTRAINT products_price_positive CHECK (price > 0),
    stock_quantity  INTEGER         NOT NULL DEFAULT 0
                                    CONSTRAINT products_stock_non_negative CHECK (stock_quantity >= 0)
);



-- # orders: pesanan yang dibuat user

CREATE TABLE orders (
    id            UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id       UUID            NOT NULL REFERENCES users(id),
    status        VARCHAR(20)     NOT NULL DEFAULT 'pending'
                                  CONSTRAINT orders_valid_status CHECK (
                                      status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled')
                                  ),
    total_amount  NUMERIC(12, 2)  NOT NULL
                                  CONSTRAINT orders_total_non_negative CHECK (total_amount >= 0),
    ordered_at    TIMESTAMP       NOT NULL DEFAULT NOW()
);



-- # order_items: tabel penghubung orders <-> products (many-to-many)
-- Satu baris = satu produk di dalam satu pesanan.
-- unit_price disimpen biar harga waktu beli tetap tercatat, walaupun harga produk nanti berubah.

CREATE TABLE order_items (
    id          UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id    UUID            NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id  UUID            NOT NULL REFERENCES products(id),
    quantity    INTEGER         NOT NULL
                                CONSTRAINT order_items_quantity_positive CHECK (quantity > 0),
    unit_price  NUMERIC(12, 2)  NOT NULL
                                CONSTRAINT order_items_unit_price_positive CHECK (unit_price > 0),
    CONSTRAINT order_items_unique_product_per_order UNIQUE (order_id, product_id)
);
