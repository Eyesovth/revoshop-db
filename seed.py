# Ngisi data contoh ke revoshop_db lewat SQLAlchemy.
# Datanya sama kayak seed.sql Checkpoint 1 (UUID-nya juga sama),
# bedanya users sekarang pakai username + password_hash.

import uuid
from decimal import Decimal

from werkzeug.security import generate_password_hash

from app import app
from extensions import db
from models import Category, Order, Product, User, order_items

U = uuid.UUID  # biar nulis UUID-nya lebih pendek

USERS = [
    # (id, username, email)
    ("d855d88c-2892-4564-b06d-950ee94603a2", "hesa",   "hesa@example.com"),
    ("37202570-038b-4d78-9a62-20a8d96b90ad", "alvian", "alvian@example.com"),
    ("890a1b57-6bd6-4126-8d52-a607d6bf39ed", "jek",    "jek@example.com"),
    ("d496cc29-939b-4030-b7ce-dbcb3f9b802a", "sam",    "sam@example.com"),
    ("fd648cd2-b42c-4680-a71a-fd0f670e3d08", "dji",    "dji@example.com"),
    ("db3f9ceb-a33f-406a-9f67-919393718981", "amanda", "amanda@example.com"),  # sengaja belum pernah order
]

CATEGORIES = [
    ("5e810f7f-de3a-4a1f-9604-c0ae26e61263", "Elektronik"),
    ("3074e359-4e94-4554-81be-7d3099a45fd5", "Fashion"),
    ("a176bb02-b82b-4c27-9b92-155c0567bee9", "Buku"),
]

PRODUCTS = [
    # (id, category_id, name, price, stock_quantity)
    ("2ad9670d-a128-4318-bf90-4281166eda70", "5e810f7f-de3a-4a1f-9604-c0ae26e61263", "Mouse Wireless",                   189000,  45),
    ("529aabef-d3af-44ca-bb34-c40f13e16188", "5e810f7f-de3a-4a1f-9604-c0ae26e61263", "Keyboard Mechanical",              450000,  20),
    ("a7de46c0-f539-4fa0-80e9-b36927d09612", "5e810f7f-de3a-4a1f-9604-c0ae26e61263", "Earphone Bluetooth",               349000,  30),
    ("43242ec6-d1be-40ce-ae05-bde77186302c", "3074e359-4e94-4554-81be-7d3099a45fd5", "Kaos Polos",                        75000, 120),
    ("14a8f6ce-fefb-4378-8bc5-90be21db621b", "3074e359-4e94-4554-81be-7d3099a45fd5", "Kemeja Flanel",                    165000,  40),
    ("10a95b6c-2be6-409d-9295-8f9083cf72e3", "3074e359-4e94-4554-81be-7d3099a45fd5", "Sneakers Canvas",                  279000,  18),
    ("d0eeeb83-36c6-49da-be6a-0ca844b09e02", "a176bb02-b82b-4c27-9b92-155c0567bee9", "Buku Atomic Habits",                98000,  60),
    ("093f3e01-9959-4127-9e6e-8d8f8b5f6af4", "a176bb02-b82b-4c27-9b92-155c0567bee9", "Buku Belajar Python untuk Pemula", 125000,  35),  # belum pernah dibeli
]

ORDERS = [
    # (id, email pemilik, status, total_amount)
    ("64c975be-5c69-447b-bedf-a3e0bd40aea6", "hesa@example.com",   "delivered", 385000),  # order 1
    ("fbea0b0a-1f1e-401d-a7fe-f68708f3dd63", "alvian@example.com", "delivered", 390000),  # order 2
    ("dfba7ea6-64e3-4b05-b373-7e6f4514ad65", "jek@example.com",    "shipped",   349000),  # order 3
    ("18150abd-69e4-4c4a-acc4-a7337718b26f", "sam@example.com",    "paid",      354000),  # order 4
    ("9ef1cf15-a17c-4e76-81fc-6d5ba15e0e5c", "dji@example.com",    "pending",   450000),  # order 5
    ("7e7c44bb-9254-493d-92df-72259882978f", "hesa@example.com",   "cancelled", 263000),  # order 6
]

ORDER_ITEMS = [
    # (order_id, product_id, quantity, unit_price)
    # Order 1 (Hesa): Mouse 189.000 + 2 x Atomic Habits 98.000 = 385.000
    ("64c975be-5c69-447b-bedf-a3e0bd40aea6", "2ad9670d-a128-4318-bf90-4281166eda70", 1, 189000),
    ("64c975be-5c69-447b-bedf-a3e0bd40aea6", "d0eeeb83-36c6-49da-be6a-0ca844b09e02", 2,  98000),
    # Order 2 (Alvian): 3 x Kaos 75.000 + Kemeja 165.000 = 390.000
    ("fbea0b0a-1f1e-401d-a7fe-f68708f3dd63", "43242ec6-d1be-40ce-ae05-bde77186302c", 3,  75000),
    ("fbea0b0a-1f1e-401d-a7fe-f68708f3dd63", "14a8f6ce-fefb-4378-8bc5-90be21db621b", 1, 165000),
    # Order 3 (Jek): Earphone 349.000
    ("dfba7ea6-64e3-4b05-b373-7e6f4514ad65", "a7de46c0-f539-4fa0-80e9-b36927d09612", 1, 349000),
    # Order 4 (Sam): Sneakers 279.000 + Kaos 75.000 = 354.000
    ("18150abd-69e4-4c4a-acc4-a7337718b26f", "10a95b6c-2be6-409d-9295-8f9083cf72e3", 1, 279000),
    ("18150abd-69e4-4c4a-acc4-a7337718b26f", "43242ec6-d1be-40ce-ae05-bde77186302c", 1,  75000),
    # Order 5 (Dji): Keyboard 450.000
    ("9ef1cf15-a17c-4e76-81fc-6d5ba15e0e5c", "529aabef-d3af-44ca-bb34-c40f13e16188", 1, 450000),
    # Order 6 (Hesa): Atomic Habits 98.000 + Kemeja 165.000 = 263.000
    ("7e7c44bb-9254-493d-92df-72259882978f", "d0eeeb83-36c6-49da-be6a-0ca844b09e02", 1,  98000),
    ("7e7c44bb-9254-493d-92df-72259882978f", "14a8f6ce-fefb-4378-8bc5-90be21db621b", 1, 165000),
]


def seed():
    # kalau kategori udah ada, berarti seed udah pernah jalan. Stop biar nggak dobel.
    if Category.query.first():
        print("Data contoh udah ada, seed dilewatin.")
        return

    # 1. users: yang email-nya udah ada (misal hasil register di Postman) dilewatin
    for user_id, username, email in USERS:
        if not User.query.filter_by(email=email).first():
            db.session.add(User(
                id=U(user_id),
                username=username,
                email=email,
                password_hash=generate_password_hash("password123"),
            ))
    db.session.flush()  # kirim ke database dulu biar id-nya bisa dipakai di bawah

    # cari id user berdasarkan email, buat dipasang ke orders
    user_ids = {u.email: u.id for u in User.query.all()}

    # 2. categories
    for category_id, name in CATEGORIES:
        db.session.add(Category(id=U(category_id), name=name))

    # 3. products
    for product_id, category_id, name, price, stock in PRODUCTS:
        db.session.add(Product(
            id=U(product_id),
            category_id=U(category_id),
            name=name,
            price=Decimal(price),
            stock_quantity=stock,
        ))

    # 4. orders
    for order_id, email, status, total in ORDERS:
        db.session.add(Order(
            id=U(order_id),
            user_id=user_ids[email],
            status=status,
            total_amount=Decimal(total),
        ))
    db.session.flush()

    # 5. order_items: diisi langsung ke tabel penghubung,
    #    soalnya quantity sama unit_price harus ikut diisi
    db.session.execute(order_items.insert(), [
        {"order_id": U(o), "product_id": U(p), "quantity": q, "unit_price": Decimal(price)}
        for o, p, q, price in ORDER_ITEMS
    ])

    db.session.commit()
    print("Seed selesai!")

    # bukti many-to-many: satu order punya banyak produk, satu produk ada di banyak order
    order_1 = db.session.get(Order, U(ORDERS[0][0]))
    kemeja = db.session.get(Product, U("14a8f6ce-fefb-4378-8bc5-90be21db621b"))
    print(f"Order 1 punya {order_1.user.username} berisi:", [p.name for p in order_1.products])
    print("Kemeja Flanel ada di order milik:", [o.user.username for o in kemeja.orders])


if __name__ == "__main__":
    with app.app_context():
        seed()