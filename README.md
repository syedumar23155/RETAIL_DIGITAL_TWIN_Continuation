# retail-digital-twin
# 🛒 Retail Digital Twin

> An AI-powered Digital Twin system designed to simulate, monitor, and optimize retail store operations through data analytics, visualization, and predictive intelligence.

---

## 📖 Overview:-

Retail Digital Twin is a virtual representation of a physical retail store that mirrors real-world operations in a digital environment. The system enables store managers and analysts to monitor inventory, simulate store layouts, analyze customer movement patterns, and make data-driven operational decisions.

Our goal is to create a scalable platform that improves efficiency, enhances customer experience, and supports smarter retail management.

---

## ✨ Key Features

### 🏪 Store Layout Simulation

* Virtual store representation
* Layout experimentation and optimization
* Scenario-based simulation

### 📦 Inventory Monitoring

* Real-time inventory tracking
* Stock level monitoring
* Inventory optimization insights

### 👥 Customer Flow Analysis

* Customer movement visualization
* Traffic pattern analysis
* Bottleneck identification

### 📈 Demand Prediction

* Historical data analysis
* Machine Learning-based forecasting
* Inventory demand estimation

### ⚙️ Operational Optimization

* Resource utilization analysis
* Performance monitoring
* Data-driven recommendations

### 📊 Interactive Dashboard

* Analytics and reporting
* Visual insights
* Operational KPIs

---

## 🛠️ Tech Stack

### Frontend

* React.js
* HTML5
* CSS3
* JavaScript

### Backend

* Python
* Flask

### Data Analysis & Machine Learning

* Pandas
* NumPy
* Scikit-learn

### Visualization

* Plotly
* Matplotlib

### Version Control

* Git
* GitHub


## 📂 Project Structure

```text
retail-digital-twin/
├── backend/
├── frontend/
├── datasets/
├── simulations/
├── notebooks/
├── docs/
├── tests/
└── screenshots/
```

## 👥 Team

| Role                 | Member        |
| -------------------- | ------------- |
| Member 01            | Syed Umar     |
| Member 02            | Furqan Ahmed  |
| Member 03           | Darzi Khaja Saleem Ahmed  |
| Member 03            | Darzi Khaja Saleem Ahmed  |



## 📌 Current Status

🟡 Planning & Research Phase


## Local Development and API Security

The Flask API requires an administrator username, password, and signing secret before it starts. There are no built-in development credentials. Set these variables in the same PowerShell session used to run the backend:

```powershell
python -m pip install -r requirements.txt duckdb
$env:ADMIN_USERNAME = "retail-admin"
$env:ADMIN_PASSWORD = Read-Host "Enter an admin password (at least 12 characters)"
$env:AUTH_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"
$env:AUTH_TOKEN_TTL = "86400"
$env:CORS_ORIGINS = "http://localhost:8080,http://127.0.0.1:8080"
python -m backend.app
```

`ADMIN_PASSWORD` must be at least 12 characters and use at least three character classes (lowercase, uppercase, digits, symbols). `AUTH_SECRET` must contain at least 32 bytes and 16 distinct characters; generate a new secret for each deployment and keep it outside source control. `AUTH_TOKEN_TTL` is a positive token lifetime in seconds. `CORS_ORIGINS` is a comma-separated list of exact browser origins. Its default only permits the local frontend on port 8080. For deployment, set it to the exact HTTPS origin serving the frontend; wildcard origins are rejected.

The frontend defaults to `http://localhost:5000` for the API. Set `VITE_API_BASE_URL` when the API is hosted elsewhere. The health endpoint and login endpoint are public; all other `/api/*` endpoints require a valid `Authorization: Bearer` token. The simulator streams SSE using an authenticated fetch request, so the token is sent in a header and never in the URL.

Do not expose Flask's built-in development server to the public internet. Use a production WSGI server and HTTPS termination for deployment.

Start the frontend in a second terminal from the project root:

```powershell
Set-Location frontend\twinretailai-main
npm install
npm run dev
```
