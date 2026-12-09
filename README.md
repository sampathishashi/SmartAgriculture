# 🌱 Smart Agriculture Management System & Agricultural Marketplace

An intelligent agriculture management platform powered by **Machine Learning, React, FastAPI and MongoDB**. The system connects farmers, agricultural agents, sellers, buyers and agricultural companies through a unified platform.

It provides soil analysis, ML-based crop recommendations, cultivation guidance, crop progress tracking, agricultural marketplace services, crop verification, quotations, orders and market analytics.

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

The following instructions are for Windows 11 using PowerShell.

### Step 1: Clone the Repository

```powershell
git clone https://github.com/sampathishashi/SmartAgriculture.git

cd SmartAgriculture
```

### Step 2: Backend Setup

Open PowerShell Terminal 1.

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\backend
```

Create a virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

Configure the JWT secret and administrator credentials.

```powershell
$env:JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"

$env:ADMIN_EMAIL = "admin@smartagri.local"

$env:ADMIN_PASSWORD = Read-Host "Enter a strong admin password"
```

The administrator password must be at least 12 characters.

Configure MongoDB:

```powershell
$env:MONGO_URL = "mongodb://127.0.0.1:27017"
```

These commands configure variables for the current PowerShell session. Configure persistent environment variables separately if required.

**Security:** Never commit passwords, JWT secrets or database credentials to GitHub.

### Step 4: Start MongoDB

Make sure MongoDB Community Server is installed and running.

Check its service:

```powershell
Get-Service MongoDB
```

If it is stopped:

```powershell
Start-Service MongoDB
```

The default connection string is:

```text
mongodb://127.0.0.1:27017
```

The application uses the `smart_agriculture` database.

Alternatively, if Docker is configured:

```powershell
docker compose up -d
```

Without a configured MongoDB connection, the application may use an in-memory mongomock database. Data stored in that database will be lost when the process restarts.

### Step 5: Train the Machine Learning Model

Open PowerShell Terminal 2.

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\ml
```

Install dependencies:

```powershell
python -m pip install -r ..\backend\requirements.txt
```

Train the model:

```powershell
python train_model.py
```

The training process generates or updates:

- `crop_model.pkl`
- `model_report.json`

The model can then be loaded by the backend prediction module.

### Step 6: Start Backend Server

Return to Terminal 1.

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\backend
```

Activate the environment if necessary:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start FastAPI:

```powershell
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 7: Frontend Setup

Open PowerShell Terminal 3.

```powershell
cd C:\Users\anjig\Desktop\SmartAgriculture\frontend
```

Install frontend dependencies:

```powershell
npm.cmd install
```

Start React:

```powershell
npm.cmd run dev
```

Frontend URL:

```text
http://localhost:5173
```

If `npm` works normally in your PowerShell environment, you can also use `npm install` and `npm run dev`.

---

## ▶️ Running the Project

Keep all three terminals open:

| Terminal | Service | URL |
|---|---|---|
| Terminal 1 | FastAPI Backend | http://127.0.0.1:8000 |
| Terminal 2 | ML Training | Training process; no server URL |
| Terminal 3 | React Frontend | http://localhost:5173 |

After training finishes, Terminal 2 can be closed.

Open the frontend:

**http://localhost:5173**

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

python smoke_test.py
```

The smoke test checks configured administrator login and several application workflows using temporary test credentials.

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

---

## 📜 License

This project is developed for academic and educational purposes. Add an appropriate open-source license before redistributing it publicly.

---

**Smart Agriculture Management System – Connecting Farmers, Technology and Markets.** 🌱