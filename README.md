# 🌱 Smart Agriculture Management System & Agricultural Marketplace

An intelligent agriculture management platform powered by **Machine Learning, React, FastAPI and MongoDB**. The system connects farmers, agricultural agents, sellers, buyers and agricultural companies through a unified platform.

It provides soil analysis, ML-based crop recommendations, cultivation guidance, crop progress tracking, agricultural marketplace services, crop verification, quotations, orders and market analytics.

## 🚦 Project Status

The core workflows for farmers, sellers, buyers, agricultural agents, companies and administrators are implemented. The backend API smoke test passes. This is an academic/demo project, not a production-ready agricultural service.

The bundled crop dataset is synthetic, market prices may be sample data, and online payments, email/SMS notifications and production deployment hardening are not implemented. Review the Current Limitations section before evaluating or deploying the project.

---

## 🚀 Project Overview

The Smart Agriculture Management System aims to improve agricultural productivity by combining machine learning with digital agricultural services.

Farmers can analyze soil information, receive crop recommendations, monitor crop growth and sell agricultural products. Agricultural agents can perform soil testing and verify crop listings. Buyers, sellers and companies can interact through the marketplace.

### User Roles

The platform supports six roles:

| Role | Responsibilities |
|---|---|
| Farmer | Soil testing, crop recommendations, cultivation tracking and selling crops |
| Seller | List agricultural products and crops for sale |
| Buyer | Browse products, request quotations and place orders |
| Agricultural Agent | Soil testing, farmer assistance and crop verification |
| Company | Participate in the agricultural marketplace and business activities |
| Admin | Manage users, agents, marketplace data and platform operations |

---

## ✨ Key Features

### 1. Authentication and Role Management
- User registration and login.
- JWT-based authentication.
- Role-based access control.
- Admin account management.
- Agricultural agent approval and rejection.
- User suspension and management.

### 2. Soil Testing and Analysis
- Farmers can book agricultural agents for soil testing.
- Agents can submit soil test reports.
- Manual soil information entry is supported.
- Soil test parameters include:
  - Nitrogen (N)
  - Phosphorus (P)
  - Potassium (K)
  - Soil pH
  - Temperature
  - Humidity
  - Rainfall
  - Soil type
  - Remarks

### 3. Machine Learning Crop Recommendation
- Random Forest, Decision Tree, SVM and KNN model experimentation.
- Soil parameter-based crop recommendation.
- Top crop recommendations with probability scores.
- Input validation.
- Model training and prediction using scikit-learn.

### 4. Cultivation Guidance
- Crop-stage-based cultivation guidance.
- Irrigation suggestions.
- Fertilizer recommendations.
- Pest and disease management suggestions.
- Weekly crop progress monitoring.

### 5. Crop Progress Tracking
- Farmers can start farming after receiving crop recommendations.
- Weekly crop condition submissions.
- Irrigation and fertilizer activity tracking.
- Pest and disease observations.
- Week-by-week progress verification.
- Next-week progression after submitting the current week's report.

### 6. Agricultural Marketplace
- Farmers and sellers can list crops.
- Agricultural agents can verify crop listings.
- Buyers and companies can browse available crops.
- Buyers can submit quotations.
- Sellers can accept, reject or counter quotations.
- Accepted quotations generate orders.

### 7. Market Analytics
- Agricultural market price management.
- Location-based market information.
- Historical sample price information.
- Market price visualization.
- Admin-managed market data.

### 8. Notifications
- In-app notifications.
- Soil report notifications.
- Crop verification notifications.
- Marketplace and quotation notifications.

### 9. Admin Dashboard
- User management.
- Agricultural agent approval.
- Farmer and seller management.
- Soil report monitoring.
- Crop listing verification monitoring.
- Marketplace management.
- Market price management.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript |
| Backend | Python, FastAPI |
| Database | MongoDB |
| Authentication | JWT, bcrypt |
| Machine Learning | Python, scikit-learn |
| Data Processing | Pandas, NumPy |
| Model Storage | Joblib |
| API Documentation | Swagger UI |
| Charts | Chart.js |
| Version Control | Git and GitHub |

---

## 📁 Project Structure

```text
SmartAgriculture/
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── smoke_test.py
│   └── reset_admin.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
│
├── ml/
│   ├── datasets/
│   ├── make_demo_dataset.py
│   ├── train_model.py
│   ├── predict.py
│   ├── guidance.py
│   ├── crop_model.pkl
│   └── model_report.json
│
├── docker-compose.yml
├── README.md
└── .gitignore
```

## 🏗️ Architecture

```mermaid
flowchart LR
    User[Farmers, agents, sellers, buyers, companies, admins]
    UI[React + Vite frontend]
    API[FastAPI backend]
    DB[(MongoDB: smart_agriculture)]
    ML[Crop recommendation module]
    Model[Trained model artifact]

    User --> UI
    UI -->|HTTP / JSON| API
    API --> DB
    API --> ML
    ML --> Model
```

## 🖼️ Screenshots

Screenshots are not currently included in the repository. Add genuine captures of the login screen, role dashboards, soil testing, crop recommendations, marketplace and admin dashboard here when available. Do not use sample data or screenshots that expose real user information.

---

## 💻 System Requirements

- Windows 10/11, Linux or macOS.
- Python 3.12 recommended.
- Node.js and npm.
- MongoDB Community Server or Docker.
- Git.
- Visual Studio Code (recommended).
- Internet connection for package installation.

---

# ⚙️ Installation and Setup

The following commands are for Windows using PowerShell. Keep the backend and frontend running in separate terminals while using the application.

### 1. Clone the repository

```powershell
git clone https://github.com/sampathishashi/SmartAgriculture.git
cd SmartAgriculture
```

### 2. Start MongoDB

Use a local MongoDB Community Server or start the repository's Docker service from the project root:

```powershell
docker compose up -d
```

For a Windows MongoDB service, check and start it if needed:

```powershell
Get-Service MongoDB
```

If the service is stopped, start it:

```powershell
Start-Service MongoDB
```

The backend uses the `smart_agriculture` database at `mongodb://127.0.0.1:27017`.

> **Important:** If `MONGO_URL` is not set, the backend deliberately falls back to in-memory `mongomock`. Its data disappears when the backend stops. Set `MONGO_URL` before starting the backend and check the startup log; if it says it is using in-memory mongomock, stop the backend and correct the configuration before entering data.

### 3. Prepare the backend environment

In PowerShell Terminal 1:

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

If the virtual environment already exists, skip its creation. You can also activate it with `.\.venv\Scripts\Activate.ps1` and use `python` instead of the full interpreter path.

### 4. Train or refresh the ML model (optional)

The repository includes a trained model artifact. Training is only needed to regenerate it or after changing the training data/code. Run this once from the ML directory:

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\ml
..\backend\.venv\Scripts\python.exe .\train_model.py
```

Training updates `crop_model.pkl` and `model_report.json`. Once training finishes, this terminal can be closed; model training is not a service and does not need to remain running.

## ▶️ Running the Smart Agriculture Project

### 1. Backend — PowerShell Terminal 1

In the backend terminal, configure environment variables for this PowerShell session. Keep the JWT secret and administrator password private:

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\backend
$env:JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"
$env:ADMIN_EMAIL = "admin@smartagri.local"
$env:ADMIN_PASSWORD = Read-Host "Enter a strong admin password"
$env:MONGO_URL = "mongodb://127.0.0.1:27017"
```

The administrator password must be at least 12 characters. These variables apply only to the current terminal session. Make sure MongoDB is running before continuing.

Check Python syntax and start FastAPI:

```powershell
.\.venv\Scripts\python.exe -m py_compile .\main.py
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Backend: [http://127.0.0.1:8000](http://127.0.0.1:8000)

Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Do not copy `main_backup.py` over `main.py` as a routine setup step. Only restore a backup if you have independently checked that it is the intended, correct source version.

### 2. Frontend — PowerShell Terminal 2

Open a second terminal:

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\frontend
npm.cmd install
npm.cmd run dev
```

Frontend: [http://localhost:5173](http://localhost:5173)

`npm.cmd install` is needed for a fresh checkout or when frontend dependencies change. Keep both the backend and frontend terminals running while using the application.

---

## 🔐 Admin Account Setup

The initial administrator can be created by setting:

```powershell
$env:ADMIN_EMAIL = "admin@smartagri.local"
$env:ADMIN_PASSWORD = "YourStrongPassword123!"
```

Set `JWT_SECRET` and `MONGO_URL` as described above before starting the backend.

For an existing MongoDB admin account, stop the backend and run the reset script from the backend directory:

```powershell
python reset_admin.py --confirm
```

The script explicitly updates the existing administrator's credentials. Check its configuration and behavior before running it.

Restart the backend afterward.

There is no default administrator password.

---

## 🔄 Application Workflow

### Farmer Workflow

1. Register as a farmer.
2. Log in to the farmer dashboard.
3. Book an agricultural agent for soil testing or enter soil details manually.
4. Receive the soil report.
5. View machine learning crop recommendations.
6. Select a crop and start farming.
7. Submit weekly crop progress reports.
8. Receive cultivation guidance.
9. List harvested crops in the marketplace.

### Agricultural Agent Workflow

1. Register as an agricultural agent.
2. Wait for administrator approval.
3. Log in after approval.
4. View soil testing requests.
5. Submit soil reports.
6. Verify crop listings.
7. Approve or reject crop verification requests.

### Seller Workflow

1. Register and log in.
2. Add agricultural products or crop listings.
3. Receive buyer quotations.
4. Accept, reject or counter quotations.
5. Manage resulting orders.

### Buyer Workflow

1. Register and log in.
2. Browse marketplace listings.
3. Select available crops.
4. Submit quotations.
5. Track orders after quotation acceptance.

### Company Workflow

1. Register as a company.
2. Log in.
3. Browse agricultural marketplace listings.
4. Participate in available business and quotation workflows.

### Admin Workflow

1. Log in using configured administrator credentials.
2. Manage registered users.
3. Approve or reject agricultural agents.
4. Monitor farmers and sellers.
5. Monitor soil reports.
6. Manage marketplace activities.
7. Update agricultural market prices.

---

## 🤖 Machine Learning Module

The machine learning module uses soil and environmental parameters to predict suitable crops.

### Input Features

| Feature | Description |
|---|---|
| N | Nitrogen content |
| P | Phosphorus content |
| K | Potassium content |
| Temperature | Environmental temperature |
| Humidity | Environmental humidity |
| pH | Soil acidity or alkalinity |
| Rainfall | Rainfall measurement |

### Algorithms Experimented With

- Random Forest
- Decision Tree
- Support Vector Machine (SVM)
- K-Nearest Neighbors (KNN)

### Prediction Output

The model returns:

- Recommended crop names.
- Top crop recommendations.
- Prediction probability scores.

**Important:** The included demonstration dataset is synthetic. Its accuracy values must not be presented as real-world agricultural performance.

For meaningful evaluation, use a genuine agricultural dataset, retrain the model and report the results generated by your own experiment.

---

## 🧪 API Testing

FastAPI provides interactive API documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

Use Swagger UI to test available endpoints.

### Authentication

```text
POST /api/auth/register
POST /api/auth/login
```

### Admin

```text
GET /api/admin/agents
PUT /api/admin/agents/{id}/approve
PUT /api/admin/agents/{id}/reject
```

The exact available endpoints can be checked in Swagger.

### Automated Backend Testing

Run:

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\backend

.\.venv\Scripts\python.exe .\smoke_test.py
```

The smoke test checks configured administrator login and several application workflows using temporary test credentials.

### Latest verified results

- **Backend API smoke test:** Passed (`ALL OK`), including registration/login, soil report and recommendation, farming progress, listing verification, quotation/order flow and notifications. The smoke test intentionally uses in-memory `mongomock`; it does not verify connectivity to a separately running MongoDB server.
- **ML report in the repository:** `model_report.json` records results from `datasets/demo_crop_data.csv`, which is synthetic: Random Forest accuracy 98.75%, Decision Tree 95.63%, SVM 100%, and KNN 100%. These are demo-dataset results, not evidence of real-world crop recommendation accuracy. Use a genuine agricultural dataset and retrain before making performance claims.

---

## 📊 Database

The project uses MongoDB to store application information.

Database:

```text
smart_agriculture
```

Application data includes:

- User accounts and roles.
- Agent approval information.
- Soil testing records.
- Crop recommendations.
- Farming progress reports.
- Crop listings.
- Quotations.
- Orders.
- Market price information.
- Notifications.

Use a persistent MongoDB database for development and testing. Do not store real user passwords in plain text.

---

## 🔒 Security

The application uses:

- JWT authentication.
- Password hashing with bcrypt.
- Role-based access control.
- Protected API endpoints.
- Administrator-controlled agent approval.
- Environment-based secret configuration.

Before production deployment, additional security improvements are required:

- HTTPS configuration.
- Restrict CORS origins.
- API rate limiting.
- Strong input validation and sanitization.
- Secure secret management.
- Database backup and recovery.
- Production logging and monitoring.

---

## ⚠️ Current Limitations

The following limitations should be considered when evaluating the project:

1. **Dataset:** The bundled dataset is synthetic demonstration data. Real agricultural data is required for meaningful evaluation.
2. **Market prices:** Initial market prices may be sample values until real mandi data is entered.
3. **Price forecasting:** Advanced market price forecasting is future scope.
4. **Cultivation guidance:** Current guidance is generic and should be validated against region-specific agricultural recommendations.
5. **Image uploads:** Crop images are not fully implemented as a storage workflow; URL fields are used.
6. **Payments:** Online payment processing is not implemented.
7. **Notifications:** The current notification system uses in-app notifications rather than email or SMS delivery.
8. **Deployment:** Additional security hardening is required before real-world production deployment.

---

## 🔮 Future Enhancements

- Integration with real agricultural datasets.
- Weather API integration.
- Crop disease detection using computer vision.
- Region-specific cultivation guidance.
- Real-time mandi price integration.
- Agricultural market price forecasting.
- Secure online payment gateway.
- Email and SMS notifications.
- Cloud deployment.
- Mobile application for farmers.
- Advanced analytics and reporting.

---

## 🎓 Academic Project Information

**Project Title:** Smart Farming and Agricultural Marketplace Using Machine Learning

**Domain:** Machine Learning, Web Development and Smart Agriculture

**Frontend:** React.js

**Backend:** FastAPI

**Database:** MongoDB

**Machine Learning:** Scikit-learn

**Purpose:** To support farmers through data-driven crop recommendations, digital soil management, cultivation monitoring and agricultural marketplace services.

---

## 👨‍💻 Developer

**GitHub:** [sampathishashi](https://github.com/sampathishashi)

**Project Repository:** [SmartAgriculture](https://github.com/sampathishashi/SmartAgriculture)

## 🤝 Contributing

Contributions and bug reports are welcome. Open an issue describing the problem or proposed change, or submit a pull request with a focused change and relevant test results. Do not include credentials, private user data or other secrets in issues, screenshots or commits.

---

## 📜 License

This project is developed for academic and educational purposes. No open-source license is currently included in the repository; until a license is added, do not assume that redistribution or reuse is permitted.

---

**Smart Agriculture Management System – Connecting Farmers, Technology and Markets.** 🌱