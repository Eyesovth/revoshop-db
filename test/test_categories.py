# tests/test_categories.py
# Test CRUD Category: tiap endpoint ada happy path sama error case.
import uuid

BUKU_ID = "a176bb02-b82b-4c27-9b92-155c0567bee9"   # kategori Buku dari seed.py
MISSING_ID = "00000000-0000-0000-0000-000000000000"  # UUID yang pasti nggak ada


def unique_name(prefix):
    # nama kategori harus unik, jadi ditambahin kode acak biar test bisa diulang
    return f"{prefix} {uuid.uuid4().hex[:8]}"


def create_category(client, name):
    return client.post("/categories", json={"name": name})


# ─── GET /categories ─────────────────────────────────────────────────
def test_get_all_categories(client):
    response = client.get("/categories")
    assert response.status_code == 200
    assert isinstance(response.get_json(), list)


def test_get_category_by_id(client):
    response = client.get(f"/categories/{BUKU_ID}")
    assert response.status_code == 200
    data = response.get_json()
    assert data["name"] == "Buku"
    assert isinstance(data["products"], list)


def test_get_category_nonexistent_returns_404(client):
    response = client.get(f"/categories/{MISSING_ID}")
    assert response.status_code == 404
    assert response.get_json()["error"] == "category not found"


# ─── POST /categories ────────────────────────────────────────────────
def test_create_category_returns_201(client):
    name = unique_name("Furniture")
    response = create_category(client, name)
    assert response.status_code == 201
    data = response.get_json()
    assert "id" in data
    assert data["name"] == name
    client.delete(f"/categories/{data['id']}")  # bersihin lagi


def test_create_category_missing_name_returns_400(client):
    response = client.post("/categories", json={})
    assert response.status_code == 400
    assert response.get_json()["error"] == "name is required"


# ─── PUT /categories/<id> ────────────────────────────────────────────
def test_update_category_returns_200(client):
    category_id = create_category(client, unique_name("Temp")).get_json()["id"]
    new_name = unique_name("Updated")
    response = client.put(f"/categories/{category_id}", json={"name": new_name})
    assert response.status_code == 200
    assert response.get_json()["name"] == new_name
    client.delete(f"/categories/{category_id}")


def test_update_category_nonexistent_returns_404(client):
    response = client.put(f"/categories/{MISSING_ID}", json={"name": "Anything"})
    assert response.status_code == 404
    assert response.get_json()["error"] == "category not found"


# ─── DELETE /categories/<id> ─────────────────────────────────────────
def test_delete_category_removes_it(client):
    category_id = create_category(client, unique_name("Throwaway")).get_json()["id"]
    response = client.delete(f"/categories/{category_id}")
    assert response.status_code == 200
    follow_up = client.get(f"/categories/{category_id}")
    assert follow_up.status_code == 404


def test_delete_category_nonexistent_returns_404(client):
    response = client.delete(f"/categories/{MISSING_ID}")
    assert response.status_code == 404


def test_delete_category_with_products_returns_409(client):
    response = client.delete(f"/categories/{BUKU_ID}")
    assert response.status_code == 409