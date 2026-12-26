# Semua tabel RevoShop versi Python. Strukturnya ngikutin schema Checkpoint 1:
# semua id pakai UUID, nama kolom sama, aturan CHECK juga dibawa.
import uuid

from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, server_default=db.text("gen_random_uuid()"))
    username = db.Column(db.String(50), nullable=False, unique=True)
    email = db.Column(db.String(255), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    # waktu dibuat diisi otomatis sama PostgreSQL (NOW()), sama kayak Checkpoint 1
    created_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    # role ditambah lewat migrasi terpisah. server_default bikin user lama otomatis jadi 'customer'
    role = db.Column(db.String(20), nullable=False, server_default="customer")

    orders = db.relationship("Order", backref="user", lazy=True)

    def to_dict(self):
        # password_hash sengaja nggak dikirim
        return {
            "id": str(self.id),
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, server_default=db.text("gen_random_uuid()"))
    name = db.Column(db.String(100), nullable=False, unique=True)

    products = db.relationship("Product", backref="category", lazy=True)
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
        }


class Product(db.Model):
    __tablename__ = "products"
    __table_args__ = (
        db.CheckConstraint("price > 0", name="products_price_positive"),
        db.CheckConstraint("stock_quantity >= 0", name="products_stock_non_negative"),
    )

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, server_default=db.text("gen_random_uuid()"))
    category_id = db.Column(db.Uuid, db.ForeignKey("categories.id"), nullable=False)
    name = db.Column(db.String(255), nullable=False)
    price = db.Column(db.Numeric(12, 2), nullable=False)
    stock_quantity = db.Column(db.Integer, nullable=False, server_default="0")

    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "price": float(self.price),
            "stock_quantity": self.stock_quantity,
            "category_id": str(self.category_id),
            "category": self.category.name if self.category else None,
        }

# order_items: tabel penghubung orders <-> products (many-to-many).
# Pakai db.Table, bukan class. Primary key-nya gabungan order_id + product_id,
# jadi satu produk cuma bisa muncul sekali di satu order.
# quantity sama unit_price tetap disimpen kayak di Checkpoint 1.
order_items = db.Table(
    "order_items",
    db.Column("order_id", db.Uuid, db.ForeignKey("orders.id", ondelete="CASCADE"), primary_key=True),
    db.Column("product_id", db.Uuid, db.ForeignKey("products.id"), primary_key=True),
    db.Column("quantity", db.Integer, nullable=False, server_default="1"),
    db.Column("unit_price", db.Numeric(12, 2), nullable=False),
    db.CheckConstraint("quantity > 0", name="order_items_quantity_positive"),
    db.CheckConstraint("unit_price > 0", name="order_items_unit_price_positive"),
)


class Order(db.Model):
    __tablename__ = "orders"
    __table_args__ = (
        db.CheckConstraint(
            "status IN ('pending', 'paid', 'shipped', 'delivered', 'cancelled')",
            name="orders_valid_status",
        ),
        db.CheckConstraint("total_amount >= 0", name="orders_total_non_negative"),
    )

    id = db.Column(db.Uuid, primary_key=True, default=uuid.uuid4, server_default=db.text("gen_random_uuid()"))
    user_id = db.Column(db.Uuid, db.ForeignKey("users.id"), nullable=False)
    status = db.Column(db.String(20), nullable=False, server_default="pending")
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)
    ordered_at = db.Column(db.DateTime, nullable=False, server_default=db.func.now())

    # order.products = produk di order ini, product.orders = order yang berisi produk ini
    products = db.relationship("Product", secondary=order_items, backref="orders", lazy=True)