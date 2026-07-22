"""
endpoints/metrics.py
====================
Model performance endpoints (admin-only for DB metrics; public for live metrics).

GET /metrics/live           — live metrics from loaded models (no DB needed)
GET /metrics/               — paginated stored training metrics (admin)
GET /metrics/feature-importance — ranked feature importance from RF
"""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1_new.deps import get_current_user
from app.db.session import get_db
from app.ml.predictor import predictor
from app.models.orm import ModelMetrics, User

router = APIRouter(prefix="/metrics", tags=["Model Metrics"])


@router.get("/live")
async def get_live_metrics(_: User = Depends(get_current_user)):
    """
    Return evaluation metrics directly from the currently loaded models.
    Does not require a DB query — data comes from metadata.json.
    """
    return {
        "metrics":            predictor.metrics(),
        "feature_importance": predictor.feature_importance(),
    }


@router.get("/feature-importance")
async def get_feature_importance(_: User = Depends(get_current_user)):
    """Return sorted feature importance from the Random Forest model."""
    fi = predictor.feature_importance()
    ranked = [
        {"rank": i + 1, "feature": k, "importance": round(v * 100, 3)}
        for i, (k, v) in enumerate(fi.items())
    ]
    return {"feature_importance": ranked}
