
"""Smart Farming & Agricultural Marketplace - FastAPI backend.
Run: uvicorn main:app --reload
(set MONGO_URL for real MongoDB; otherwise in-memory mongomock is used)
"""

import os
import uuid
import datetime as dt
import sys
import mongomock
from typing import Optional, Any

import bcrypt
import jwt

from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# ---------- ML MODULE PATH ----------
# Project structure:
# SmartAgriculture/
#   backend/main.py
#   ml/predict.py
#   ml/guidance.py
#   ml/crop_model.pkl

ML_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "ml")
)

sys.path.insert(0, ML_PATH)

from predict import recommend as ml_recommend
from guidance import weekly_guidance, crop_weeks


# ---------- CONFIGURATION ----------

SECRET = os.getenv("JWT_SECRET", "")
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")

if not SECRET or len(SECRET) < 32:
    raise RuntimeError("JWT_SECRET must be set to a value at least 32 characters long")

if bool(ADMIN_EMAIL) != bool(ADMIN_PASSWORD):
    raise RuntimeError("Set both ADMIN_EMAIL and ADMIN_PASSWORD to seed an admin account")

if ADMIN_PASSWORD and len(ADMIN_PASSWORD) < 12:
    raise RuntimeError("ADMIN_PASSWORD must be at least 12 characters long")

WEEK_DAYS = int(os.getenv("WEEK_DAYS", "7"))

ROLES = {"farmer", "seller", "buyer", "agent", "company", "admin"}


# ---------- DATABASE ----------

MONGO_URL = os.getenv("MONGO_URL")

if MONGO_URL:
    from pymongo import MongoClient
    db = MongoClient(MONGO_URL)["smart_agriculture"]
else:
    import mongomock

    db = mongomock.MongoClient()["smart_agriculture"]

    print(
        "!! MONGO_URL not set: using in-memory mongomock "
        "(data lost on restart)"
    )


# ---------- FASTAPI APPLICATION ----------

app = FastAPI(title="Smart Agriculture API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


# ---------- COMMON FUNCTIONS ----------

now = lambda: dt.datetime.now(
    dt.timezone(dt.timedelta(hours=5, minutes=30))
).isoformat(timespec="seconds")

uid = lambda: uuid.uuid4().hex[:12]


def clean(d):
    if d is None:
        return None

    d = dict(d)
    d["id"] = str(d.pop("_id"))
    d.pop("password", None)

    return d


def many(c, q=None):
    return [clean(x) for x in db[c].find(q or {})]


def notify(user_id, msg):
    db.notifications.insert_one({
        "_id": uid(),
        "receiver_id": user_id,
        "message": msg,
        "timestamp": now(),
        "read": False
    })


# ---------- AUTHENTICATION ----------

def user_dep(authorization: str = Header(None)):
    try:
        data = jwt.decode(
            (authorization or "").replace("Bearer ", ""),
            SECRET,
            algorithms=["HS256"]
        )

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing token"
        )

    # New tokens store MongoDB IDs as strings. Older MongoDB records
    # may still use BSON ObjectId values, so support both formats.
    user_id = data.get("sub")
    id_values = [user_id]

    try:
        from bson import ObjectId
        if ObjectId.is_valid(user_id):
            id_values.append(ObjectId(user_id))
    except (TypeError, ValueError):
        pass

    u = db.users.find_one({"_id": {"$in": id_values}})

    if not u or u.get("suspended"):
        raise HTTPException(
            status_code=403,
            detail="Account unavailable"
        )

    return clean(u)


def need(*roles):

    def dep(u=Depends(user_dep)):

        if u["role"] not in roles:
            raise HTTPException(
                status_code=403,
                detail=f"Requires role: {', '.join(roles)}"
            )

        return u

    return dep


def make_token(u):
    return jwt.encode(
        {
            "sub": str(u["_id"]),
            "exp": dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=2)
        },
        SECRET,
        algorithm="HS256"
    )


# ---------- AUTH REQUEST MODELS ----------

class Register(BaseModel):
    name: str
    email: str
    password: str
    role: str
    phone: str = ""
    profile: dict = {}


class Login(BaseModel):
    email: str
    password: str


# ---------- REGISTER ----------

@app.post("/api/auth/register")
def register(b: Register):

    if b.role not in ROLES - {"admin"}:
        raise HTTPException(400, "Invalid role")

    if db.users.find_one({"email": b.email.lower()}):
        raise HTTPException(409, "Email already registered")

    u = {
        "_id": uid(),
        "name": b.name,
        "email": b.email.lower(),
        "phone": b.phone,
        "role": b.role,
        "profile": b.profile,

        "password": bcrypt.hashpw(
            b.password.encode(),
            bcrypt.gensalt()
        ).decode(),

        "approved": b.role != "agent",
        "suspended": False,
        "created_at": now()
    }

    db.users.insert_one(u)

    if b.role == "agent":

        for a in db.users.find({"role": "admin"}):
            notify(
                a["_id"],
                f"New agent '{b.name}' awaits approval"
            )

    return {
        "message": "Registered" + (
            " - awaiting admin approval"
            if b.role == "agent" else ""
        ),
        "user": clean(u)
    }


# ---------- LOGIN ----------

@app.post("/api/auth/login")
def login(b: Login):

    u = db.users.find_one({
        "email": b.email.lower()
    })

    if not u or not bcrypt.checkpw(
        b.password.encode(),
        u["password"].encode()
    ):
        raise HTTPException(401, "Wrong email or password")

    if u.get("suspended"):
        raise HTTPException(403, "Account suspended")

    if u.get("role") == "agent" and not u.get("approved"):
        raise HTTPException(403, "Agent account awaiting approval")

    return {
        "token": make_token(u),
        "user": clean(u)
    }


@app.get("/api/auth/me")
def me(u=Depends(user_dep)):
    return u


# ---------- APPROVED AGENTS ----------

@app.get("/api/agents")
def agents(u=Depends(user_dep)):

    return [
        {
            "id": a["_id"],
            "name": a["name"],
            "phone": a["phone"],
            "service_area": a["profile"].get("service_area", "")
        }
        for a in db.users.find({
            "role": "agent",
            "approved": True,
            "suspended": False
        })
    ]


# ---------- SOIL TESTING ----------

class SoilValues(BaseModel):
    N: float
    P: float
    K: float
    ph: float
    temperature: float
    humidity: float
    rainfall: float

    soil_type: str = ""
    remarks: str = ""


class Booking(BaseModel):
    agent_id: Optional[str] = None
    location: str = ""
    land_area: float = 0
    date: str = ""

    manual: Optional[SoilValues] = None


def save_report(
    farmer_id,
    v: SoilValues,
    source,
    agent_id=None,
    booking_id=None
):

    r = {
        "_id": uid(),
        "farmer_id": farmer_id,
        "agent_id": agent_id,
        "booking_id": booking_id,
        "source": source,
        "created_at": now(),
        **v.model_dump()
    }

    db.soil_reports.insert_one(r)

    return r


# ---------- BOOK SOIL TEST ----------

@app.post("/api/soil/book")
def book(b: Booking, u=Depends(need("farmer"))):

    if b.manual:

        r = save_report(
            u["id"],
            b.manual,
            "manual"
        )

        return {
            "message": "Manual soil record saved",
            "report": clean(r)
        }

    if not b.agent_id or not db.users.find_one({
        "_id": b.agent_id,
        "role": "agent",
        "approved": True
    }):
        raise HTTPException(400, "Select an approved agent")

    bk = {
        "_id": uid(),
        "farmer_id": u["id"],
        "farmer_name": u["name"],
        "agent_id": b.agent_id,
        "location": b.location,
        "land_area": b.land_area,
        "date": b.date,
        "status": "Pending",
        "created_at": now()
    }

    db.soil_tests.insert_one(bk)

    notify(
        b.agent_id,
        f"New soil test booking from {u['name']} on {b.date}"
    )

    return {
        "message": "Booking sent to agent",
        "booking": clean(bk)
    }


# ---------- VIEW BOOKINGS ----------

@app.get("/api/soil/bookings")
def bookings(u=Depends(need("farmer", "agent"))):

    return many(
        "soil_tests",
        {
            "farmer_id" if u["role"] == "farmer" else "agent_id": u["id"]
        }
    )


# ---------- AGENT SOIL REPORT ----------

class AgentReport(SoilValues):
    booking_id: str


@app.post("/api/soil/report")
def agent_report(b: AgentReport, u=Depends(need("agent"))):

    bk = db.soil_tests.find_one({
        "_id": b.booking_id,
        "agent_id": u["id"]
    })

    if not bk:
        raise HTTPException(404, "Booking not found")

    r = save_report(
        bk["farmer_id"],
        b,
        "agent",
        u["id"],
        b.booking_id
    )

    db.soil_tests.update_one(
        {"_id": b.booking_id},
        {
            "$set": {
                "status": "Completed",
                "report_id": r["_id"]
            }
        }
    )

    notify(
        bk["farmer_id"],
        "Your soil report is ready"
    )

    return clean(r)


# ---------- FARMER SOIL REPORTS ----------

@app.get("/api/soil/reports")
def reports(u=Depends(need("farmer"))):

    return many(
        "soil_reports",
        {"farmer_id": u["id"]}
    )


# ---------- ML CROP RECOMMENDATION ----------

class RecIn(BaseModel):
    report_id: Optional[str] = None
    values: Optional[SoilValues] = None


@app.post("/api/crop/recommend")
def crop_recommend(b: RecIn, u=Depends(need("farmer"))):

    if b.report_id:

        r = db.soil_reports.find_one({
            "_id": b.report_id,
            "farmer_id": u["id"]
        })

        if not r:
            raise HTTPException(404, "Report not found")

        v = {
            k: r[k]
            for k in [
                "N", "P", "K",
                "ph", "temperature",
                "humidity", "rainfall"
            ]
        }

    elif b.values:
        v = b.values.model_dump()

    else:
        raise HTTPException(
            400,
            "Provide report_id or values"
        )

    try:
        top = ml_recommend(v, 3)

    except FileNotFoundError:
        raise HTTPException(
            500,
            "Model not trained. Run: python ml/train_model.py"
        )

    except ValueError as e:
        raise HTTPException(400, str(e))

    rec = {
        "_id": uid(),
        "farmer_id": u["id"],
        "report_id": b.report_id,
        "inputs": v,
        "recommendations": top,
        "created_at": now()
    }

    db.crop_recommendations.insert_one(rec)

    return {
        "status": "success",
        "recommended_crop": top[0]["crop"],
        "top": top,
        "id": rec["_id"]
    }


# ---------- FARMING CYCLE: WEEKLY MONITORING ----------

class CycleStart(BaseModel):
    crop: str
    report_id: Optional[str] = None
    start_date: Optional[str] = None


def cycle_view(c):

    start = dt.date.fromisoformat(c["start_date"])
    days = (dt.date.today() - start).days

    week_now = max(1, days // WEEK_DAYS + 1)

    prog = {
        p["week"]: p
        for p in db.weekly_progress.find({
            "cycle_id": c["_id"]
        })
    }

    unlocked = min(
        week_now,
        c["total_weeks"],
        (max(prog) + 1) if prog else 1
    )

    weeks = []

    for w in range(1, c["total_weeks"] + 1):

        prev = prog.get(w - 1)

        status = (
            "Submitted" if w in prog
            else (
                "Due" if w <= unlocked
                else (
                    "Locked" if w <= week_now
                    else "Upcoming"
                )
            )
        )

        weeks.append({
            "week": w,
            "status": status,

            "guidance": weekly_guidance(
                c["crop"],
                w,
                c["total_weeks"],
                prev["input"] if prev else None
            ) if w <= unlocked else None,

            "submission": clean(prog[w]) if w in prog else None
        })

    return {
        **clean(c),
        "current_week": week_now,
        "unlocked_week": unlocked,
        "weeks": weeks
    }


@app.post("/api/cycle/start")
def cycle_start(b: CycleStart, u=Depends(need("farmer"))):

    c = {
        "_id": uid(),
        "farmer_id": u["id"],
        "crop": b.crop,
        "report_id": b.report_id,
        "start_date": b.start_date or dt.date.today().isoformat(),
        "total_weeks": crop_weeks(b.crop),
        "status": "Active",
        "created_at": now()
    }

    db.farming_cycles.insert_one(c)

    return cycle_view(c)


@app.get("/api/cycle")
def cycles(u=Depends(need("farmer"))):

    return [
        cycle_view(c)
        for c in db.farming_cycles.find({
            "farmer_id": u["id"]
        })
    ]


# ---------- WEEKLY PROGRESS ----------

class Progress(BaseModel):
    cycle_id: str
    week: int
    condition: str = ""
    plant_height_cm: Optional[float] = None
    watering: str = ""
    fertilizer: str = ""
    pest_observation: str = ""
    photo_urls: list[str] = []
    remarks: str = ""


@app.post("/api/cycle/progress")
def progress(b: Progress, u=Depends(need("farmer"))):

    c = db.farming_cycles.find_one({
        "_id": b.cycle_id,
        "farmer_id": u["id"]
    })

    if not c:
        raise HTTPException(404, "Cycle not found")

    v = cycle_view(c)

    w = next(
        (x for x in v["weeks"] if x["week"] == b.week),
        None
    )

    if not w or w["status"] != "Due":
        raise HTTPException(
            400,
            f"Week {b.week} is not open for submission "
            f"(status: {w['status'] if w else 'n/a'})"
        )

    db.weekly_progress.insert_one({
        "_id": uid(),
        "cycle_id": b.cycle_id,
        "week": b.week,
        "input": b.model_dump(
            exclude={"cycle_id", "week"}
        ),
        "submitted_at": now(),
        "verified": False
    })

    return cycle_view(c)


# ---------- HARVEST ----------

class Harvest(BaseModel):
    cycle_id: str
    quantity_quintals: float
    date: str


@app.post("/api/cycle/harvest")
def harvest(b: Harvest, u=Depends(need("farmer"))):

    c = db.farming_cycles.find_one({
        "_id": b.cycle_id,
        "farmer_id": u["id"]
    })

    if not c:
        raise HTTPException(404, "Cycle not found")

    db.farming_cycles.update_one(
        {"_id": b.cycle_id},
        {"$set": {"status": "Completed"}}
    )

    h = {
        "_id": uid(),
        "farmer_id": u["id"],
        "crop": c["crop"],
        "quantity_quintals": b.quantity_quintals,
        "date": b.date
    }

    db.harvests.insert_one(h)

    return clean(h)


@app.get("/api/harvests")
def harvests(u=Depends(need("farmer"))):

    return many(
        "harvests",
        {"farmer_id": u["id"]}
    )


# ---------- MARKET PRICES ----------

class Price(BaseModel):
    crop: str
    market: str
    location: str
    price: float
    date: str


@app.get("/api/market/prices")
def prices(crop: Optional[str] = None, u=Depends(user_dep)):

    rows = many(
        "market_prices",
        {"crop": crop} if crop else None
    )

    return sorted(
        rows,
        key=lambda r: r["date"]
    )


@app.post("/api/market/prices")
def add_price(b: Price, u=Depends(need("admin"))):

    db.market_prices.insert_one({
        "_id": uid(),
        **b.model_dump()
    })

    return {"ok": True}


# ---------- LISTINGS & VERIFICATION ----------

class Listing(BaseModel):
    crop: str
    variety: str = ""
    quantity_quintals: float
    expected_price: float
    location: str
    harvest_date: str = ""
    photo_urls: list[str] = []
    contact: str = ""
    agent_id: str


@app.post("/api/listings")
def create_listing(b: Listing, u=Depends(need("farmer", "seller"))):

    if not db.users.find_one({
        "_id": b.agent_id,
        "role": "agent",
        "approved": True
    }):
        raise HTTPException(400, "Select an approved agent")

    l = {
        "_id": uid(),
        "owner_id": u["id"],
        "owner_name": u["name"],
        "owner_role": u["role"],
        **b.model_dump(),
        "status": "Verification Pending",
        "created_at": now()
    }

    db.crop_listings.insert_one(l)

    notify(
        b.agent_id,
        f"Crop verification request: {b.crop} from {u['name']}"
    )

    return clean(l)


@app.get("/api/listings/mine")
def my_listings(u=Depends(need("farmer", "seller"))):

    return many(
        "crop_listings",
        {"owner_id": u["id"]}
    )


@app.get("/api/listings")
def public_listings(
    crop: Optional[str] = None,
    location: Optional[str] = None,
    max_price: Optional[float] = None,
    u=Depends(need("buyer", "company", "admin"))
):

    q: dict[str, Any] = {
        "status": "Published"
    }

    if crop:
        q["crop"] = {
            "$regex": crop,
            "$options": "i"
        }

    if location:
        q["location"] = {
            "$regex": location,
            "$options": "i"
        }

    if max_price:
        q["expected_price"] = {
            "$lte": max_price
        }

    return many("crop_listings", q)


# ---------- AGENT VERIFICATION ----------

@app.get("/api/verify/requests")
def verify_requests(u=Depends(need("agent"))):

    return many(
        "crop_listings",
        {"agent_id": u["id"]}
    )


class Verify(BaseModel):
    quality: str
    measured_quantity: float
    suggested_price: Optional[float] = None
    remarks: str = ""
    approve: bool = True


@app.post("/api/verify/{lid}")
def verify(lid: str, b: Verify, u=Depends(need("agent"))):

    l = db.crop_listings.find_one({
        "_id": lid,
        "agent_id": u["id"]
    })

    if not l:
        raise HTTPException(404, "Listing not assigned to you")

    ver = {
        "agent_id": u["id"],
        **b.model_dump(),
        "verified_at": now()
    }

    # Seller's asking price is never silently replaced.
    # Agent's suggestion is stored separately.

    db.crop_listings.update_one(
        {"_id": lid},
        {
            "$set": {
                "status": "Published" if b.approve else "Rejected",
                "verification": ver,
                "quantity_quintals": b.measured_quantity,
                "quality": b.quality
            }
        }
    )

    notify(
        l["owner_id"],
        f"Your {l['crop']} listing was "
        f"{'verified and published' if b.approve else 'rejected'}"
    )

    return {"ok": True}


# ---------- ENQUIRIES / QUOTATIONS / NEGOTIATION ----------

class Enquiry(BaseModel):
    listing_id: str
    quantity_quintals: float
    offered_price: float
    message: str = ""
    delivery: str = "pickup"


@app.post("/api/enquiries")
def enquire(b: Enquiry, u=Depends(need("buyer", "company"))):

    l = db.crop_listings.find_one({
        "_id": b.listing_id,
        "status": "Published"
    })

    if not l:
        raise HTTPException(404, "Listing not available")

    if b.quantity_quintals > l["quantity_quintals"]:
        raise HTTPException(
            400,
            "Requested quantity exceeds availability"
        )

    e = {
        "_id": uid(),
        "listing_id": b.listing_id,
        "crop": l["crop"],
        "buyer_id": u["id"],
        "buyer_name": u["name"],
        "seller_id": l["owner_id"],
        "seller_price": l["expected_price"],
        **b.model_dump(exclude={"listing_id"}),
        "status": "Pending",
        "history": [],
        "created_at": now()
    }

    db.enquiries.insert_one(e)

    notify(
        l["owner_id"],
        f"New quotation received for your {l['crop']} listing"
    )

    return clean(e)


@app.get("/api/enquiries")
def enquiries(u=Depends(need("farmer", "seller", "buyer", "company"))):

    return many(
        "enquiries",
        {
            "seller_id"
            if u["role"] in ("farmer", "seller")
            else "buyer_id": u["id"]
        }
    )


class Respond(BaseModel):
    action: str
    counter_price: Optional[float] = None


@app.post("/api/enquiries/{eid}/respond")
def respond(
    eid: str,
    b: Respond,
    u=Depends(need("farmer", "seller", "buyer", "company"))
):

    e = db.enquiries.find_one({"_id": eid})

    if not e or u["id"] not in (e["seller_id"], e["buyer_id"]):
        raise HTTPException(404, "Enquiry not found")

    other = (
        e["buyer_id"]
        if u["id"] == e["seller_id"]
        else e["seller_id"]
    )

    if b.action == "counter":

        if not b.counter_price:
            raise HTTPException(400, "counter_price required")

        upd = {
            "$set": {
                "status": "Negotiation",
                "offered_price": b.counter_price
            },
            "$push": {
                "history": {
                    "by": u["id"],
                    "price": b.counter_price,
                    "at": now()
                }
            }
        }

    elif b.action in ("accept", "reject"):

        upd = {
            "$set": {
                "status": (
                    "Accepted"
                    if b.action == "accept"
                    else "Rejected"
                )
            }
        }

    else:
        raise HTTPException(
            400,
            "action must be accept/reject/counter"
        )

    db.enquiries.update_one(
        {"_id": eid},
        upd
    )

    if b.action == "accept":

        db.orders.insert_one({
            "_id": uid(),
            "enquiry_id": eid,
            "buyer_id": e["buyer_id"],
            "seller_id": e["seller_id"],
            "crop": e["crop"],
            "quantity_quintals": e["quantity_quintals"],
            "agreed_price": e["offered_price"],
            "status": "Confirmed",
            "created_at": now()
        })

    notify(
        other,
        f"Your enquiry for {e['crop']} was updated: {b.action}"
    )

    return {"ok": True}


@app.get("/api/orders")
def orders(u=Depends(need("farmer", "seller", "buyer", "company"))):

    return many(
        "orders",
        {
            "$or": [
                {"buyer_id": u["id"]},
                {"seller_id": u["id"]}
            ]
        }
    )


# ---------- COMPANY POSTS ----------

class Post(BaseModel):
    crop_required: str
    quantity_quintals: float
    quality: str = ""
    expected_price: float
    location: str
    last_date: str = ""
    description: str = ""


@app.post("/api/company/posts")
def company_post(b: Post, u=Depends(need("company"))):

    p = {
        "_id": uid(),
        "company_id": u["id"],
        "company_name": u["name"],
        **b.model_dump(),
        "status": "Posted",
        "created_at": now()
    }

    db.company_posts.insert_one(p)

    return clean(p)


@app.get("/api/company/posts")
def posts(u=Depends(user_dep)):

    return many(
        "company_posts",
        {"company_id": u["id"]}
        if u["role"] == "company"
        else None
    )


# ---------- NOTIFICATIONS ----------

@app.get("/api/notifications")
def notifs(u=Depends(user_dep)):

    return sorted(
        many(
            "notifications",
            {"receiver_id": u["id"]}
        ),
        key=lambda n: n["timestamp"],
        reverse=True
    )


@app.post("/api/notifications/read")
def read_all(u=Depends(user_dep)):

    db.notifications.update_many(
        {"receiver_id": u["id"]},
        {"$set": {"read": True}}
    )

    return {"ok": True}


# ---------- ADMIN ----------

@app.get("/api/admin/users")
def admin_users(u=Depends(need("admin"))):
    return many("users")


@app.post("/api/admin/users/{uid_}/approve")
def approve(uid_: str, u=Depends(need("admin"))):

    db.users.update_one(
        {"_id": uid_},
        {"$set": {"approved": True}}
    )

    notify(uid_, "Your account was approved")

    return {"ok": True}


@app.post("/api/admin/users/{uid_}/suspend")
def suspend(
    uid_: str,
    suspended: bool = True,
    u=Depends(need("admin"))
):

    db.users.update_one(
        {"_id": uid_},
        {"$set": {"suspended": suspended}}
    )

    return {"ok": True}


@app.get("/api/admin/stats")
def stats(u=Depends(need("admin"))):

    return {
        c: db[c].count_documents({})
        for c in [
            "users",
            "soil_reports",
            "crop_recommendations",
            "farming_cycles",
            "crop_listings",
            "enquiries",
            "orders"
        ]
    }


# ---------- SEED DEFAULT DATA ----------

@app.on_event("startup")
def seed():

    if ADMIN_EMAIL and ADMIN_PASSWORD and not db.users.find_one({"role": "admin"}):

        db.users.insert_one({
            "_id": uid(),
            "name": "Admin",
            "email": ADMIN_EMAIL.lower(),
            "phone": "",
            "role": "admin",
            "profile": {},

            "password": bcrypt.hashpw(
                ADMIN_PASSWORD.encode(),
                bcrypt.gensalt()
            ).decode(),

            "approved": True,
            "suspended": False,
            "created_at": now()
        })

    if (
        db.market_prices.count_documents({}) == 0
        and os.getenv("SEED_SAMPLE_PRICES", "1") == "1"
    ):

        import random
        random.seed(1)

        # SAMPLE DATA ONLY.
        # Replace with real mandi prices using POST /api/market/prices.

        base = {
            "Rice": 2400,
            "Maize": 2000,
            "Cotton": 6800,
            "Chickpea": 5300
        }

        for crop, b in base.items():

            for m, loc in [
                ("Market A", "Hyderabad"),
                ("Market B", "Warangal"),
                ("Market C", "Nizamabad")
            ]:

                for i in range(12):

                    d = (
                        dt.date.today()
                        - dt.timedelta(days=(11 - i) * 7)
                    ).isoformat()

                    db.market_prices.insert_one({
                        "_id": uid(),
                        "crop": crop,
                        "market": m,
                        "location": loc,
                        "price": round(
                            b * random.uniform(.93, 1.08)
                        ),
                        "date": d,
                        "sample": True
                    })
