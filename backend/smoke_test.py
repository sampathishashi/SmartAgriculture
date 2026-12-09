"""End-to-end API smoke test: python smoke_test.py (uses in-memory DB)."""
import os
import secrets

import bcrypt
import mongomock
from reset_admin import reset_admin

os.environ.pop("MONGO_URL", None)
os.environ["WEEK_DAYS"] = "1"
_SMOKE_ADMIN_EMAIL = "admin@local.test"
_SMOKE_ADMIN_PASSWORD = secrets.token_urlsafe(24)
os.environ["JWT_SECRET"] = secrets.token_urlsafe(32)
os.environ["ADMIN_EMAIL"] = _SMOKE_ADMIN_EMAIL
os.environ["ADMIN_PASSWORD"] = _SMOKE_ADMIN_PASSWORD

from fastapi.testclient import TestClient
import main

c = TestClient(main.app); c.__enter__()


def test_admin_reset():
    users = mongomock.MongoClient()["admin_recovery_test"]["users"]
    users.insert_one({
        "_id": "existing-admin",
        "email": "old-admin@local.test",
        "role": "admin",
        "password": "old-hash",
    })
    password = secrets.token_urlsafe(24)

    reset_admin(users, "admin@local.test", password)

    admin = users.find_one({"_id": "existing-admin"})
    assert admin["email"] == "admin@local.test"
    assert bcrypt.checkpw(password.encode(), admin["password"].encode())
    assert users.count_documents({"role": "admin"}) == 1

    users.insert_one({
        "_id": "existing-user",
        "email": "taken@local.test",
        "role": "farmer",
        "password": "unmodified",
    })
    try:
        reset_admin(users, "taken@local.test", secrets.token_urlsafe(24))
    except ValueError as error:
        assert "already used" in str(error)
    else:
        raise AssertionError("Reset must reject an email owned by another user")
    assert users.find_one({"_id": "existing-admin"})["email"] == "admin@local.test"

    users.insert_one({
        "_id": "second-admin",
        "email": "second-admin@local.test",
        "role": "admin",
        "password": "another-hash",
    })
    try:
        reset_admin(users, "admin@local.test", secrets.token_urlsafe(24))
    except ValueError as error:
        assert "exactly one admin" in str(error)
    else:
        raise AssertionError("Reset must reject ambiguous admin records")


test_admin_reset()


def register(role, email, **profile):
    response = c.post("/api/auth/register", json={
        "name": role.title(),
        "email": email,
        "password": "pw12345",
        "role": role,
        "profile": profile,
    })
    assert response.status_code == 200, response.text
    return response.json()["user"]["id"]


def login(email, password="pw12345"):
    response = c.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    user = response.json()
    return {"Authorization": "Bearer " + user["token"]}, user["user"]["id"]


fid = register("farmer", "f@x.com")
aid = register("agent", "a@x.com", service_area="Hyderabad")
register("buyer", "b@x.com")
admin_registration = c.post("/api/auth/register", json={
    "name": "Public Admin",
    "email": "public-admin@local.test",
    "password": "not-an-admin-password",
    "role": "admin",
})
assert admin_registration.status_code == 400, admin_registration.text
assert c.post("/api/auth/login", json={
    "email": "public-admin@local.test",
    "password": "not-an-admin-password",
}).status_code == 401

AD, _ = login(_SMOKE_ADMIN_EMAIL, _SMOKE_ADMIN_PASSWORD)
admin_user = main.db.users.find_one({"role": "admin"})
assert admin_user["role"] == "admin"
assert admin_user["password"] != _SMOKE_ADMIN_PASSWORD
assert c.post("/api/auth/login", json={
    "email": _SMOKE_ADMIN_EMAIL,
    "password": "incorrect-admin-password",
}).status_code == 401

assert c.post(f"/api/admin/users/{aid}/approve", headers=AD).status_code == 200
A, _ = login("a@x.com")
F, _ = login("f@x.com")
B, _ = login("b@x.com")
bk = c.post("/api/soil/book", headers=F, json={"agent_id": aid, "location": "X", "land_area": 2, "date": "2026-12-01"}).json()["booking"]
sv = dict(N=90, P=42, K=43, ph=6.5, temperature=23, humidity=82, rainfall=230)
rep = c.post("/api/soil/report", headers=A, json={**sv, "booking_id": bk["id"]}).json()
rr = c.post("/api/crop/recommend", headers=F, json={"report_id": rep["id"]}); print(rr.status_code, rr.text[:300]); rec = rr.json(); print("recommend:", rec["top"])
cy = c.post("/api/cycle/start", headers=F, json={"crop": rec["recommended_crop"], "start_date": "2026-11-01"}).json()
print("cycle weeks:", cy["total_weeks"], "unlocked:", cy["unlocked_week"])
r = c.post("/api/cycle/progress", headers=F, json={"cycle_id": cy["id"], "week": 2, "condition": "ok"}); assert r.status_code == 400  # must submit week 1 first
r = c.post("/api/cycle/progress", headers=F, json={"cycle_id": cy["id"], "week": 1, "condition": "good", "pest_observation": "aphids"}); assert r.status_code == 200
print("week2 guidance:", r.json()["weeks"][1]["guidance"]["activities"])
l = c.post("/api/listings", headers=F, json={"crop": "Rice", "quantity_quintals": 50, "expected_price": 2500, "location": "Hyderabad", "agent_id": aid}).json()
assert c.get("/api/listings", headers=B).json() == []
c.post(f"/api/verify/{l['id']}", headers=A, json={"quality": "Grade A", "measured_quantity": 48, "approve": True})
pub = c.get("/api/listings", headers=B).json(); assert len(pub) == 1
e = c.post("/api/enquiries", headers=B, json={"listing_id": l["id"], "quantity_quintals": 20, "offered_price": 2400}).json()
c.post(f"/api/enquiries/{e['id']}/respond", headers=F, json={"action": "counter", "counter_price": 2450})
c.post(f"/api/enquiries/{e['id']}/respond", headers=B, json={"action": "accept"})
print("orders:", c.get("/api/orders", headers=B).json()[0]["agreed_price"], "| prices rows:", len(c.get("/api/market/prices?crop=Rice", headers=F).json()))
print("farmer notifications:", [n["message"] for n in c.get("/api/notifications", headers=F).json()])
print("ALL OK")
