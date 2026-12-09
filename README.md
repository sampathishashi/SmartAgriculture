# Smart Farming and Agricultural Marketplace Using Machine Learning

React + FastAPI + MongoDB + scikit-learn. Six roles: Farmer, Seller, Buyer, Agricultural Agent, Company, Admin.

## Structure
```
backend/   FastAPI app (main.py), requirements.txt, smoke_test.py
ml/        make_demo_dataset.py, train_model.py, predict.py, guidance.py, crop_model.pkl, model_report.json
frontend/  React + Vite + Chart.js
```

## Run (3 terminals)
**1. Train the model** (re-run on your machine; the shipped .pkl was built with a different scikit-learn version)
```
cd ml
pip install -r ../backend/requirements.txt
python train_model.py
```
**2. Backend**
```
cd backend
# Set JWT_SECRET to a random value of at least 32 characters.
# Set ADMIN_EMAIL and ADMIN_PASSWORD before first startup to create an admin.
uvicorn main:app --reload --port 8000        # API docs: http://localhost:8000/docs
```
Without `MONGO_URL` it uses an in-memory mongomock database (data is lost on restart).
For real MongoDB: `docker compose up -d` then `export MONGO_URL=mongodb://localhost:27017` (Windows: `set MONGO_URL=...`).
`JWT_SECRET` is required and must be at least 32 characters. `ADMIN_EMAIL` and `ADMIN_PASSWORD` are optional as a pair; when both are set, they create the initial admin account if one does not exist. The admin password must be at least 12 characters. No default admin account or JWT secret is provided. `WEEK_DAYS` defaults to 7 (set to 1 to demo weekly progression in minutes of testing); set `SEED_SAMPLE_PRICES=0` to skip sample prices.

For an existing MongoDB admin account, stop the backend, set `MONGO_URL`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD`, then run `python reset_admin.py --confirm` from `backend/`. This explicitly updates the single existing admin's email and bcrypt-hashed password; it refuses missing or duplicate admin accounts and email conflicts. It does not delete data or expose an HTTP reset endpoint. Restart the backend afterward.

**3. Frontend**
```
cd frontend
npm install
npm run dev                                    # http://localhost:5173
```
Set `VITE_API_URL` (see .env.example) if the API is not on localhost:8000.

Verify the backend any time: `cd backend && python smoke_test.py` (checks configured admin login and rejects public admin registration, then runs farmer -> agent -> ML -> weekly cycle -> verification -> quotation -> order with throwaway credentials).

## Demo walkthrough
1. Configure `ADMIN_EMAIL` and `ADMIN_PASSWORD` before the backend's first startup, then sign in with those credentials. Register an **agent**, then approve it under Users.
2. Register a **farmer** -> Soil test -> book the agent (or enter values manually).
3. Agent: Soil tests -> fill form. Farmer gets a notification, opens Recommendation, starts farming.
4. My farming: submit each week's progress to unlock the next (weeks never complete just because time passed).
5. Farmer/Seller: Sell crops -> choose agent. Agent: Crop verification -> approve. Listing is published.
6. Buyer/Company: Browse -> send quotation. Farmer/Seller: accept / reject / counter. Accepting creates an order.

## Honest limitations (say these in your viva)
- **Dataset:** the zip trains on a *synthetic demo dataset* so it runs offline. For your report, download the real Kaggle "Crop Recommendation Dataset", save as `ml/datasets/Crop_recommendation.csv` and re-run `train_model.py` (it prefers that file). Report only metrics from your own run (`ml/model_report.json`); the demo-data accuracy is meaningless.
- **Market prices** are sample values until the admin adds real mandi prices (Admin -> Market data, or `POST /api/market/prices`). Forecasting is future scope.
- **Cultivation guidance** is generic stage-based text in `ml/guidance.py`; replace with verified crop/region-specific advice (KVK / agriculture university).
- Photos are not uploaded (only URL fields exist); payments are not processed; no email/SMS delivery (in-app notifications only).
- Security hardening still needed before real deployment: HTTPS, restrict CORS, rate limiting, and input sanitisation.
- Dissertation mentions Flask in places; this project uses FastAPI consistently.
