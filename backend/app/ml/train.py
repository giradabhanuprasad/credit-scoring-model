"""
ml/train.py
===========
End-to-end training pipeline.

Steps
-----
1. Generate / load synthetic dataset
2. Feature engineering (adds 4 derived features)
3. Class balancing via SMOTE
4. Train Logistic Regression, Decision Tree, Random Forest
5. Evaluate: accuracy, precision, recall, F1, ROC-AUC, 5-fold CV
6. Calibrate SHAP TreeExplainer on Random Forest
7. Persist: model .pkl files + metadata.json

Run directly:
    python -m app.ml.train
"""

import json
import warnings
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
import shap
from imblearn.over_sampling import SMOTE
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

# ── Constants ─────────────────────────────────────────────────────────────────
SAVE_DIR = Path(__file__).parent / "models" / "saved"
SAVE_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_STATE = 42
N_SAMPLES    = 15_000  # training dataset size

BASE_FEATURES = [
    "age", "annual_income", "employment_years", "num_credit_lines",
    "credit_utilization", "num_late_payments", "num_derogatory_marks",
    "total_debt", "monthly_expenses", "savings_balance",
    "num_credit_inquiries", "loan_to_income_ratio", "debt_to_income_ratio",
    "payment_history_score", "credit_age_months", "num_accounts",
]
TARGET = "default"


# ── Dataset generation ────────────────────────────────────────────────────────

def generate_dataset(n: int = N_SAMPLES, seed: int = RANDOM_STATE) -> pd.DataFrame:
    """
    Produce a realistic synthetic credit dataset with ~25% default rate.
    Feature distributions mirror real-world credit bureau data.
    """
    rng = np.random.default_rng(seed)

    age             = rng.integers(18, 75, n)
    annual_income   = rng.lognormal(mean=10.6, sigma=0.6, size=n).clip(8_000, 350_000)
    employment_years = rng.exponential(4, n).clip(0, 40)
    num_credit_lines = rng.integers(1, 21, n)
    credit_utilization = rng.beta(2, 3, n).clip(0.01, 1.0)
    num_late_payments   = rng.poisson(1.8, n).clip(0, 15)
    num_derogatory_marks = rng.poisson(0.9, n).clip(0, 8)
    total_debt        = annual_income * rng.uniform(0.1, 5.0, n)
    monthly_expenses  = (annual_income / 12) * rng.uniform(0.35, 0.99, n)
    savings_balance   = (annual_income * rng.uniform(-0.8, 1.5, n)).clip(0)
    num_credit_inquiries = rng.poisson(2.0, n).clip(0, 20)
    credit_age_months = rng.integers(3, 361, n)
    num_accounts      = rng.integers(1, 26, n)

    loan_to_income = total_debt / annual_income
    dti            = (monthly_expenses * 12 / annual_income).clip(0, 2.0)
    payment_score  = (
        100
        - num_late_payments * 9
        - num_derogatory_marks * 18
        + employment_years * 0.4
    ).clip(0, 100)

    # Risk score drives target: top 25% → default
    risk = (
        credit_utilization * 30
        + num_late_payments * 12
        + num_derogatory_marks * 20
        + loan_to_income * 10
        + dti * 15
        + num_credit_inquiries * 3
        - payment_score * 0.4
        - (annual_income / 50_000) * 5
        - employment_years * 0.8
        + rng.normal(0, 8, n)
    )
    default = (risk >= np.percentile(risk, 75)).astype(int)

    return pd.DataFrame({
        "age": age,
        "annual_income": annual_income.astype(int),
        "employment_years": employment_years.round(1),
        "num_credit_lines": num_credit_lines,
        "credit_utilization": credit_utilization.round(4),
        "num_late_payments": num_late_payments,
        "num_derogatory_marks": num_derogatory_marks,
        "total_debt": total_debt.astype(int),
        "monthly_expenses": monthly_expenses.astype(int),
        "savings_balance": savings_balance.astype(int),
        "num_credit_inquiries": num_credit_inquiries,
        "loan_to_income_ratio": loan_to_income.round(4),
        "debt_to_income_ratio": dti.round(4),
        "payment_history_score": payment_score.round(1),
        "credit_age_months": credit_age_months,
        "num_accounts": num_accounts,
        TARGET: default,
    })


# ── Feature engineering ───────────────────────────────────────────────────────

def engineer_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """
    Add four derived interaction features and return updated DataFrame
    alongside the full feature list (base + engineered).
    """
    df = df.copy()
    df["savings_buffer_months"] = (
        df["savings_balance"] / (df["monthly_expenses"] + 1)
    ).clip(0, 50)
    df["composite_risk_score"] = (
        df["num_late_payments"] * 8
        + df["num_derogatory_marks"] * 15
        + df["credit_utilization"] * 20
        + df["num_credit_inquiries"] * 3
    )
    df["credit_health_index"] = (
        df["payment_history_score"] / 100
        * (1 + df["credit_age_months"] / 120)
        * (1 + df["employment_years"] / 20)
    )
    df["monthly_debt_burden"] = df["total_debt"] / (df["annual_income"] / 12 + 1)

    all_features = BASE_FEATURES + [
        "savings_buffer_months",
        "composite_risk_score",
        "credit_health_index",
        "monthly_debt_burden",
    ]
    return df, all_features


# ── Evaluation ────────────────────────────────────────────────────────────────

def evaluate_model(name: str, pipeline: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> Dict:
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    return {
        "model": name,
        "accuracy":          round(float(accuracy_score(y_test, y_pred)), 4),
        "precision":         round(float(precision_score(y_test, y_pred, zero_division=0)), 4),
        "recall":            round(float(recall_score(y_test, y_pred, zero_division=0)), 4),
        "f1_score":          round(float(f1_score(y_test, y_pred, zero_division=0)), 4),
        "roc_auc":           round(float(roc_auc_score(y_test, y_prob)), 4),
        "confusion_matrix":  confusion_matrix(y_test, y_pred).tolist(),
        "report":            classification_report(y_test, y_pred),
    }


# ── Main training routine ─────────────────────────────────────────────────────

def train() -> Dict:
    print("=" * 60)
    print("  CreditScore Pro — ML Training Pipeline")
    print("=" * 60)

    # 1. Data
    print("\n📊  Generating dataset …")
    df = generate_dataset()
    df, all_features = engineer_features(df)
    X, y = df[all_features], df[TARGET]
    print(f"    Samples  : {len(X):,}")
    print(f"    Features : {len(all_features)}")
    print(f"    Default% : {y.mean() * 100:.1f}%")

    # 2. Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    # 3. SMOTE
    print("\n⚖️   Balancing classes with SMOTE …")
    smote = SMOTE(random_state=RANDOM_STATE)
    X_bal, y_bal = smote.fit_resample(X_train, y_train)
    print(f"    Resampled size: {len(X_bal):,}")

    # 4. Model configs
    configs: Dict[str, Pipeline] = {
        "logistic_regression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(
                max_iter=1000, C=1.0,
                class_weight="balanced", random_state=RANDOM_STATE,
            )),
        ]),
        "decision_tree": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", DecisionTreeClassifier(
                max_depth=10, min_samples_split=15,
                min_samples_leaf=8, class_weight="balanced",
                random_state=RANDOM_STATE,
            )),
        ]),
        "random_forest": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", RandomForestClassifier(
                n_estimators=300, max_depth=15,
                min_samples_split=8, min_samples_leaf=4,
                class_weight="balanced", n_jobs=-1,
                random_state=RANDOM_STATE,
            )),
        ]),
    }

    # 5. Train + evaluate
    all_metrics: Dict[str, Dict] = {}
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    for model_name, pipeline in configs.items():
        print(f"\n🚀  Training {model_name} …")
        pipeline.fit(X_bal, y_bal)

        cv_scores = cross_val_score(
            pipeline, X_bal, y_bal, cv=cv, scoring="roc_auc", n_jobs=-1
        )
        metrics = evaluate_model(model_name, pipeline, X_test, y_test)
        metrics["cv_auc_mean"] = round(float(cv_scores.mean()), 4)
        metrics["cv_auc_std"]  = round(float(cv_scores.std()), 4)
        all_metrics[model_name] = metrics

        print(f"    Acc={metrics['accuracy']}  P={metrics['precision']}  R={metrics['recall']}  F1={metrics['f1_score']}  AUC={metrics['roc_auc']}  CV={metrics['cv_auc_mean']}±{metrics['cv_auc_std']}")

        joblib.dump(pipeline, SAVE_DIR / f"{model_name}.pkl")
        print(f"    💾  Saved → {model_name}.pkl")

    # 6. Feature importance from Random Forest
    rf_clf = configs["random_forest"].named_steps["clf"]
    importances = rf_clf.feature_importances_
    feat_imp = dict(sorted(
        zip(all_features, importances.round(5).tolist()),
        key=lambda x: x[1], reverse=True,
    ))

    # 7. SHAP TreeExplainer — fit on a sample of training data
    print("\n🔍  Building SHAP explainer …")
    X_scaled = configs["random_forest"].named_steps["scaler"].transform(X_train)
    background = shap.sample(X_scaled, 100)  # small background for speed
    explainer = shap.TreeExplainer(rf_clf, background)
    joblib.dump(explainer, SAVE_DIR / "shap_explainer.pkl")
    print("    💾  Saved → shap_explainer.pkl")

    # 8. Persist metadata
    best = max(all_metrics, key=lambda k: all_metrics[k]["roc_auc"])
    metadata = {
        "features":           all_features,
        "base_features":      BASE_FEATURES,
        "feature_importance": feat_imp,
        "metrics":            all_metrics,
        "best_model":         best,
        "version":            "1.0.0",
        "dataset_stats": {
            "n_samples":    int(len(X)),
            "default_rate": round(float(y.mean()), 4),
            "n_features":   len(all_features),
        },
    }
    with open(SAVE_DIR / "metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\n✅  Training complete — best model: {best} (AUC {all_metrics[best]['roc_auc']})")
    return metadata


if __name__ == "__main__":
    train()
