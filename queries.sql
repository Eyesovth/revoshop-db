
-- === RevoShop Database - Contoh Query ===


-- # 1. WHERE + ORDER BY + LIMIT (brief)
-- 5 produk termahal yang stoknya masih ada.


SELECT name, price, stock_quantity
FROM products
WHERE stock_quantity > 0
ORDER BY price DESC
LIMIT 5;



-- # 2. WHERE + ORDER BY + LIMIT (brief)
-- 3 pesanan terbaru yang nggak dibatalin.
-- Diurutin pakai ordered_at, soalnya UUID itu acak & gabisa untuk urutin.

SELECT status, total_amount, ordered_at
FROM orders
WHERE status <> 'cancelled'
ORDER BY ordered_at DESC
LIMIT 3;



-- # 3. JOIN: semua pesanan + nama pembelinya

SELECT u.full_name AS customer, o.status, o.total_amount, o.ordered_at
FROM orders o
INNER JOIN users u ON o.user_id = u.id
ORDER BY o.ordered_at;



-- # 4. JOIN 4 tabel: isi detail tiap pesanan
-- Satu baris = satu produk di dalam pesanan.

SELECT
    u.full_name     AS customer,
    o.ordered_at,
    p.name          AS product,
    oi.quantity,
    oi.unit_price,
    oi.quantity * oi.unit_price AS subtotal
FROM orders o
INNER JOIN users        u  ON o.user_id     = u.id
INNER JOIN order_items  oi ON oi.order_id   = o.id
INNER JOIN products     p  ON oi.product_id = p.id
ORDER BY o.ordered_at, p.name;



-- # 5. Jumlah pesanan per user, termasuk yang belum pernah order
-- Pakai COUNT(o.id), bukan COUNT(*), biar Amanda kehitung 0.

SELECT u.full_name, COUNT(o.id) AS total_orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.id, u.full_name
ORDER BY total_orders DESC, u.full_name;


