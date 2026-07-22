# CreditScore Pro

> Production-ready AI credit scoring system — FastAPI · React · PostgreSQL · SHAP

**Built for CodeAlpha Internship | Bhanu Prasad Girada — B.Tech AIML, DSU Trichy (2023–2027)**

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CREDITSCORE PRO                                     │
│                                                                             │
│  ┌─────────────┐      ┌──────────────────┐      ┌──────────────────────┐   │
│  │  React 18   │ HTTP │   FastAPI + UV   │ SQL  │   PostgreSQL 16      │   │
│  │  Tailwind   │─────▶│   uvicorn        │─────▶│   5 tables           │   │
│  │  Zustand    │      │   JWT Auth       │      │   JSONB SHAP store   │   │
│  │  Recharts   │      │   CORS           │      │   Audit log          │   │
│  └─────────────┘      └────────┬─────────┘      └──────────────────────┘   │
│                                │                                            │
│                    ┌───────────▼───────────┐                               │
│                    │  ML Inference Layer   │                               │
│                    │  ─────────────────    │                               │
│                    │  Feature Engineering  │                               │
│                    │  (20 features)        │                               │
│                    │                       │                               │
│                    │  ┌─────────────────┐  │                               │
│                    │  │ Random Forest   │  │ ← Primary (AUC 0.991)        │
│                    │  │ Logistic Reg.   │  │                               │
│                    │  │ Decision Tree   │  │                               │
│                    │  └────────┬────────┘  │                               │
│                    │           │           │                               │
│                    │  ┌────────▼────────┐  │                               │
│                    │  │ SHAP Explainer  │  │ ← TreeExplainer              │
│                    │  │ Top-5 factors   │  │                               │
│                    │  │ Risk/Protective │  │                               │
│                    │  └─────────────────┘  │                               │
│                    └───────────────────────┘                               │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Folder Structure

```
creditscore/
├── backend/
│   ├── app/
│   │   ├── main.py                     ← FastAPI app factory + lifespan
│   │   ├── core/
│   │   │   ├── config.py               ← Pydantic Settings (env vars)
│   │   │   └── security.py             ← JWT + bcrypt utilities
│   │   ├── db/
│   │   │   └── session.py              ← Async SQLAlchemy engine + get_db()
│   │   ├── models/
│   │   │   └── orm.py                  ← All 5 ORM table definitions
│   │   ├── schemas/
│   │   │   └── schemas.py              ← Pydantic request/response shapes
│   │   ├── services/
│   │   │   ├── auth_service.py         ← Register, authenticate, get_user
│   │   │   └── loan_service.py         ← Submit, score, retrieve applications
│   │   ├── api/v1/
│   │   │   ├── deps.py                 ← get_current_user dependency
│   │   │   └── endpoints/
│   │   │       ├── auth.py             ← /auth/register, /auth/login, /auth/me
│   │   │       ├── loans.py            ← /loans/ CRUD
│   │   │       └── metrics.py          ← /metrics/live, /metrics/feature-importance
│   │   └── ml/
│   │       ├── train.py                ← Full training pipeline
│   │       ├── predictor.py            ← Singleton inference + SHAP
│   │       └── models/saved/           ← Trained .pkl files + metadata.json
│   ├── migrations/
│   │   ├── env.py                      ← Alembic configuration
│   │   └── versions/
│   │       └── 001_initial_schema.py   ← Initial DB migration
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   └── src/
│       ├── main.jsx                    ← React entry + router
│       ├── index.css                   ← Tailwind + design tokens
│       ├── utils/
│       │   └── api.js                  ← Axios client + API modules
│       ├── store/
│       │   └── authStore.js            ← Zustand auth state (sessionStorage)
│       ├── components/
│       │   ├── ui/
│       │   │   ├── index.jsx           ← Spinner, Alert, Input, Badge, StatCard
│       │   │   └── ScoreGauge.jsx      ← Animated circular FICO gauge
│       │   ├── dashboard/
│       │   │   └── Sidebar.jsx         ← Persistent nav sidebar
│       │   ├── loan/
│       │   │   ├── LoanForm.jsx        ← 16-field application form
│       │   │   └── ScoreResult.jsx     ← Score card + probability pills
│       │   └── explainer/
│       │       └── SHAPPanel.jsx       ← SHAP waterfall + recommendation
│       └── pages/
│           ├── LoginPage.jsx
│           ├── RegisterPage.jsx
│           ├── DashboardLayout.jsx     ← Auth guard + sidebar layout
│           ├── OverviewPage.jsx        ← Dashboard home with stats
│           ├── ApplyPage.jsx           ← Form + result side-by-side
│           ├── HistoryPage.jsx         ← Paginated applications table
│           ├── ApplicationDetailPage.jsx ← Full detail + SHAP
│           └── MetricsPage.jsx         ← Model performance dashboard
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Database Schema

```sql
users              → id, email, full_name, hashed_password, role, is_active
loan_applications  → id, user_id, status, [16 financial features], loan_amount, loan_purpose
credit_scores      → id, application_id, score, credit_band, risk_label,
                     default_probability, shap_values (JSONB), top_factors (JSONB),
                     recommendation
model_metrics      → id, model_name, accuracy, precision, recall, f1_score, roc_auc,
                     confusion_matrix (JSONB), feature_importance (JSONB)
audit_logs         → id, user_id, event_type, entity_type, entity_id, ip_address, extra (JSONB)
```

---

## ML Pipeline

### Features (20 total)

| # | Feature | Description |
|---|---------|-------------|
| 1 | `age` | Applicant age |
| 2 | `annual_income` | Annual income (₹) |
| 3 | `employment_years` | Current employer tenure |
| 4 | `num_credit_lines` | Open revolving accounts |
| 5 | `credit_utilization` | Used / available credit (0–1) |
| 6 | `num_late_payments` | Late payments in 24 months |
| 7 | `num_derogatory_marks` | Defaults, charge-offs, bankruptcies |
| 8 | `total_debt` | Outstanding balance sum |
| 9 | `monthly_expenses` | Fixed + variable monthly costs |
| 10 | `savings_balance` | Current savings account balance |
| 11 | `num_credit_inquiries` | Hard pulls in 12 months |
| 12 | `loan_to_income_ratio` | Total debt / annual income |
| 13 | `debt_to_income_ratio` | Monthly obligations / monthly income |
| 14 | `payment_history_score` | 0–100 internal reliability score |
| 15 | `credit_age_months` | Age of oldest credit account |
| 16 | `num_accounts` | Total financial accounts |
| 17† | `savings_buffer_months` | Savings / monthly expenses |
| 18† | `composite_risk_score` | Weighted derogatory composite |
| 19† | `credit_health_index` | Positive behaviour composite |
| 20† | `monthly_debt_burden` | Debt / (income / 12) |

*†Engineered features — derived at both training and inference time.*

### Model Results

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|-------|----------|-----------|--------|----|---------|
| Logistic Regression | 95.0% | 88.8% | 91.7% | 90.2% | **99.1%** |
| Decision Tree | 92.7% | 83.1% | 89.1% | 86.0% | 96.5% |
| Random Forest | 94.5% | 85.9% | 93.3% | 89.5% | 98.8% |

All trained on 15,000 samples with SMOTE class balancing and 5-fold cross-validation.

---

## Quick Start

### Option A — Local development (recommended for development)

**Prerequisites**: Python 3.12+, Node 20+, PostgreSQL 16+

```bash
# 1. Clone and set up env
cp .env.example .env
# Edit .env — set DATABASE_URL to your local Postgres instance

# 2. Backend setup
cd backend
pip install -r requirements.txt
python -m app.ml.train               # train all models (~60 seconds)
uvicorn app.main:app --reload --port 8000

# 3. Frontend setup (new terminal)
cd frontend
npm install
npm run dev                          # http://localhost:5173
```

### Option B — Docker Compose (all-in-one)

```bash
# Start all services (Postgres + API + React)
docker-compose up --build

# In a separate terminal, run migrations
docker exec creditscore_api alembic upgrade head

# Open
open http://localhost:5173
```

### Applying Migrations Manually

```bash
cd backend
alembic upgrade head          # apply all migrations
alembic revision --autogenerate -m "describe change"  # create new migration
alembic downgrade -1          # roll back one step
```

---

## API Reference

Base URL: `http://localhost:8000/api/v1`  
Interactive docs: `http://localhost:8000/api/docs`

### Authentication

| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | Get access + refresh tokens |
| GET | `/auth/me` | Current user profile |

### Loan Applications

| Method | Path | Description |
|--------|------|-------------|
| POST | `/loans/` | Submit application → triggers ML scoring |
| GET | `/loans/` | List user's applications (paginated) |
| GET | `/loans/{id}` | Full application detail + credit score |

### Model Metrics

| Method | Path | Description |
|--------|------|-------------|
| GET | `/metrics/live` | Live metrics from loaded models |
| GET | `/metrics/feature-importance` | RF feature importance ranking |

### Example Request — Submit Application

```bash
curl -X POST http://localhost:8000/api/v1/loans/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "age": 32,
    "annual_income": 720000,
    "employment_years": 5.5,
    "num_credit_lines": 4,
    "credit_utilization": 0.28,
    "num_late_payments": 1,
    "num_derogatory_marks": 0,
    "total_debt": 250000,
    "monthly_expenses": 35000,
    "savings_balance": 120000,
    "num_credit_inquiries": 2,
    "loan_to_income_ratio": 0.35,
    "debt_to_income_ratio": 0.58,
    "payment_history_score": 82,
    "credit_age_months": 72,
    "num_accounts": 6,
    "loan_amount": 500000,
    "loan_purpose": "Home renovation"
  }'
```

### Example Response

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "approved",
  "loan_purpose": "Home renovation",
  "loan_amount": 500000,
  "credit_score": {
    "score": 818,
    "credit_band": "Exceptional",
    "risk_label": "LOW RISK",
    "default_probability": 0.0094,
    "creditworthy_probability": 0.9906,
    "model_used": "random_forest",
    "top_factors": [
      {
        "feature": "Payment History Score",
        "value": 82.0,
        "shap_value": -0.142,
        "direction": "protective"
      },
      {
        "feature": "Composite Risk Score",
        "value": 33.6,
        "shap_value": -0.098,
        "direction": "protective"
      }
    ],
    "recommendation": "Your credit profile is strong (score: 818 — Exceptional). You meet our creditworthiness criteria."
  }
}
```

---

## Real-World Dataset Upgrades

For production deployment, replace the synthetic dataset with:

| Dataset | Source | Size | Features |
|---------|--------|------|----------|
| Give Me Some Credit | Kaggle | 150K rows | 10 |
| Home Credit Default Risk | Kaggle | 307K rows | 120+ |
| LendingClub Loans | Kaggle | 890K rows | 145 |
| German Credit (UCI) | UCI ML Repo | 1K rows | 20 |
| Taiwan Credit (UCI) | UCI ML Repo | 30K rows | 23 |
| **CIBIL API (India)** | cibil.com | Real-time | Bureau data |

---

## CodeAlpha Checklist

- [x] Binary classification (default / no default)
- [x] Logistic Regression
- [x] Decision Tree
- [x] Random Forest
- [x] Precision, Recall, F1-Score, ROC-AUC
- [x] Feature engineering (4 derived features)
- [x] SMOTE class balancing
- [x] 5-fold cross-validation
- [x] SHAP explainability (top-5 factors per decision)
- [x] User registration + login (JWT)
- [x] Loan application form (16 financial fields)
- [x] Credit score output (300–850 FICO-style)
- [x] Risk classification (LOW / HIGH RISK)
- [x] Decision explanation (SHAP + plain-language recommendation)
- [x] FastAPI backend
- [x] React + Tailwind CSS frontend
- [x] PostgreSQL (users, applications, credit_scores, model_metrics, audit_logs)
- [x] Audit logging for compliance
- [x] Alembic migrations
- [x] Docker Compose
- [x] Modular, documented, production-ready code
