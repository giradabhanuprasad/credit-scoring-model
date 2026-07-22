"""
ml/predictor.py
===============
Singleton prediction service.

Responsibilities
----------------
- Load trained model pipelines + SHAP explainer from disk
- Apply identical feature engineering to live inputs
- Compute FICO-style credit score (300–850)
- Produce ranked SHAP factor explanations
- Generate plain-language decision recommendation
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
import shap

SAVE_DIR = Path(__file__).parent / "models" / "saved"

# FICO-style score bands
CREDIT_BANDS: List[Tuple[int, int, str, str]] = [
    (800, 850, "Exceptional",  "#00C853"),
    (740, 799, "Very Good",    "#64DD17"),
    (670, 739, "Good",         "#FFD600"),
    (580, 669, "Fair",         "#FF6D00"),
    (300, 579, "Poor",         "#D50000"),
]

# Human-readable feature labels for SHAP output
FEATURE_LABELS = {
    "age":                   "Age",
    "annual_income":         "Annual Income",
    "employment_years":      "Employment Duration",
    "num_credit_lines":      "Open Credit Lines",
    "credit_utilization":    "Credit Utilisation Ratio",
    "num_late_payments":     "Late Payments (24 months)",
    "num_derogatory_marks":  "Derogatory Marks",
    "total_debt":            "Total Outstanding Debt",
    "monthly_expenses":      "Monthly Expenses",
    "savings_balance":       "Savings Balance",
    "num_credit_inquiries":  "Credit Inquiries (12 months)",
    "loan_to_income_ratio":  "Loan-to-Income Ratio",
    "debt_to_income_ratio":  "Debt-to-Income Ratio",
    "payment_history_score": "Payment History Score",
    "credit_age_months":     "Credit History Age",
    "num_accounts":          "Total Accounts",
    "savings_buffer_months": "Savings Buffer (months)",
    "composite_risk_score":  "Composite Risk Score",
    "credit_health_index":   "Credit Health Index",
    "monthly_debt_burden":   "Monthly Debt Burden",
}


class CreditPredictor:
    """Thread-safe singleton that handles all ML inference."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._loaded = False
        return cls._instance

    # ── Initialisation ────────────────────────────────────────────────────────

    def load(self) -> None:
        """Load models from disk (called once at startup)."""
        if self._loaded:
            return

        meta_path = SAVE_DIR / "metadata.json"
        if not meta_path.exists():
            raise FileNotFoundError(
                "Models not found. Run: python -m app.ml.train"
            )

        with open(meta_path) as f:
            self._meta = json.load(f)

        self._features: List[str] = self._meta["features"]
        self._models: Dict = {
            name: joblib.load(SAVE_DIR / f"{name}.pkl")
            for name in ["logistic_regression", "decision_tree", "random_forest"]
        }

        # SHAP explainer (Random Forest only for speed)
        shap_path = SAVE_DIR / "shap_explainer.pkl"
        self._explainer = joblib.load(shap_path) if shap_path.exists() else None

        # Scaler for transforming inputs before SHAP
        self._rf_scaler = self._models["random_forest"].named_steps["scaler"]

        self._loaded = True

    # ── Feature engineering (mirrors train.py) ────────────────────────────────

    def _build_feature_row(self, raw: Dict) -> pd.DataFrame:
        df = pd.DataFrame([raw])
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
        return df[self._features]

    # ── Score conversion ──────────────────────────────────────────────────────

    @staticmethod
    def _prob_to_score(prob_default: float) -> int:
        raw = 850 - (prob_default ** 0.5) * 550
        return int(np.clip(raw, 300, 850))

    @staticmethod
    def _score_band(score: int) -> Tuple[str, str]:
        for lo, hi, label, color in CREDIT_BANDS:
            if lo <= score <= hi:
                return label, color
        return "Unknown", "#9E9E9E"

    # ── SHAP explanation ──────────────────────────────────────────────────────

    def _explain(self, X_raw: pd.DataFrame, feature_values: Dict) -> List[Dict]:
        """Return top-5 SHAP factors sorted by absolute impact."""
        if self._explainer is None:
            return []

        X_scaled = self._rf_scaler.transform(X_raw)
        sv = self._explainer.shap_values(X_scaled)

        # sv shape: (n_samples, n_features, n_classes) or (n_samples, n_features)
        if isinstance(sv, list):
            shap_row = np.array(sv[1])[0]  # class 1 (default)
        elif sv.ndim == 3:
            shap_row = sv[0, :, 1]
        else:
            shap_row = sv[0]

        factors = []
        for feat, sv_val in zip(self._features, shap_row):
            factors.append({
                "feature":    FEATURE_LABELS.get(feat, feat),
                "value":      round(float(feature_values.get(feat, 0)), 4),
                "shap_value": round(float(sv_val), 4),
                "direction":  "risk" if sv_val > 0 else "protective",
            })

        # Sort by absolute impact, return top 5
        return sorted(factors, key=lambda x: abs(x["shap_value"]), reverse=True)[:5]

    # ── Recommendation text ───────────────────────────────────────────────────

    @staticmethod
    def _make_recommendation(raw: Dict, score: int, band: str, is_high_risk: bool) -> str:
        parts = []
        if is_high_risk:
            parts.append(f"Based on your credit profile, this application carries elevated risk (score: {score} — {band}).")
            if raw.get("credit_utilization", 0) > 0.30:
                parts.append("Reducing credit card utilisation below 30% would improve your score significantly.")
            if raw.get("num_late_payments", 0) > 0:
                parts.append("Clearing outstanding late payment records and setting up automatic payments will strengthen your history.")
            if raw.get("num_derogatory_marks", 0) > 0:
                parts.append("Resolving collections or charge-offs is critical before reapplying.")
            if raw.get("debt_to_income_ratio", 0) > 0.43:
                parts.append("Your debt-to-income ratio exceeds the 43% guideline — paying down existing balances is recommended.")
        else:
            parts.append(f"Your credit profile is strong (score: {score} — {band}).")
            parts.append("You meet our creditworthiness criteria. A loan officer will review your application shortly.")
            if raw.get("credit_utilization", 0) > 0.20:
                parts.append("Keeping utilisation below 20% would push your score even higher.")
        return " ".join(parts)

    # ── Public API ────────────────────────────────────────────────────────────

    def predict(self, raw: Dict, model_name: str = "random_forest") -> Dict:
        """
        Run credit scoring inference.

        Args:
            raw:        Dict of raw feature values (matches LoanApplicationCreate fields).
            model_name: Which model to use for the primary prediction.

        Returns:
            Structured result dict ready to be stored as CreditScore.
        """
        self.load()

        X = self._build_feature_row(raw)
        pipeline = self._models[model_name]
        prob_default = float(pipeline.predict_proba(X)[0, 1])
        score        = self._prob_to_score(prob_default)
        band, color  = self._score_band(score)
        is_high_risk = prob_default >= 0.50
        top_factors  = self._explain(X, raw)
        recommendation = self._make_recommendation(raw, score, band, is_high_risk)

        return {
            "score":                    score,
            "credit_band":              band,
            "band_color":               color,
            "risk_label":               "HIGH RISK" if is_high_risk else "LOW RISK",
            "default_probability":      round(prob_default, 4),
            "creditworthy_probability": round(1 - prob_default, 4),
            "model_used":               model_name,
            "model_version":            self._meta.get("version", "1.0.0"),
            "top_factors":              top_factors,
            "recommendation":           recommendation,
        }

    def predict_all(self, raw: Dict) -> Dict[str, Dict]:
        """Run the same input through all three models."""
        self.load()
        return {name: self.predict(raw, model_name=name) for name in self._models}

    def metrics(self) -> Dict:
        self.load()
        return self._meta.get("metrics", {})

    def feature_importance(self) -> Dict:
        self.load()
        return self._meta.get("feature_importance", {})


# Module-level singleton
predictor = CreditPredictor()
