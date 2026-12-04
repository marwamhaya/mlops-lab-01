"""
API FastAPI de prédiction de churn pour le lab MLOps.

Le service charge le modèle courant indiqué dans registry/current_model.txt,
expose les endpoints /health et /predict et journalise les prédictions
dans logs/predictions.log au format JSON.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Optional

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator


ROOT: Path = Path(__file__).resolve().parents[1]
MODELS_DIR: Path = ROOT / "models"
REGISTRY_DIR: Path = ROOT / "registry"
CURRENT_MODEL_PATH: Path = REGISTRY_DIR / "current_model.txt"
LOG_PATH: Path = ROOT / "logs" / "predictions.log"

app = FastAPI(title="MLOps Lab 01 - Churn API")


class PredictRequest(BaseModel):
    """Données nécessaires à une prédiction de churn."""

    tenure_months: int = Field(..., ge=0, le=200)
    num_complaints: int = Field(..., ge=0, le=50)
    avg_session_minutes: float = Field(..., ge=0.0, le=500.0)
    plan_type: str
    region: str
    request_id: Optional[str] = None

    @field_validator("plan_type", "region")
    @classmethod
    def reject_blank_category(cls, value: str) -> str:
        """Rejette les chaînes vides après suppression des espaces."""
        cleaned_value = value.strip()
        if not cleaned_value:
            raise ValueError("Ce champ doit contenir au moins un caractère.")
        return cleaned_value


_model_cache: dict[str, Any] = {"name": None, "model": None}


def get_current_model_name() -> str:
    """Lit le nom du modèle actif dans le registre."""
    if not CURRENT_MODEL_PATH.exists():
        raise FileNotFoundError(
            "Aucun modèle courant. Lancer train.py (avec gate) d'abord."
        )

    name = CURRENT_MODEL_PATH.read_text(encoding="utf-8").strip()
    if not name:
        raise FileNotFoundError(
            "Fichier current_model.txt vide. Aucun modèle activé."
        )

    return name


def load_model_if_needed() -> tuple[str, Any]:
    """Charge le modèle actif et le conserve en mémoire."""
    name = get_current_model_name()

    if _model_cache["name"] == name and _model_cache["model"] is not None:
        return name, _model_cache["model"]

    path = MODELS_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Modèle introuvable sur disque : {path}")

    model = joblib.load(path)
    _model_cache["name"] = name
    _model_cache["model"] = model

    return name, model


def log_prediction(payload: dict[str, Any]) -> None:
    """Ajoute une ligne JSON au journal des prédictions."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(payload, ensure_ascii=False) + "\n")


@app.get("/health")
def health() -> dict[str, Any]:
    """Vérifie qu'un modèle courant est configuré."""
    try:
        model_name = get_current_model_name()
        return {"status": "ok", "current_model": model_name}
    except Exception as exc:  # pragma: no cover - simple endpoint de debug
        return {"status": "error", "detail": str(exc)}


@app.post("/predict")
def predict(req: PredictRequest) -> dict[str, Any]:
    """Prédit le churn à partir des données validées et journalise le résultat."""
    try:
        model_name, model = load_model_if_needed()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    features = {
        "tenure_months": req.tenure_months,
        "num_complaints": req.num_complaints,
        "avg_session_minutes": req.avg_session_minutes,
        "plan_type": req.plan_type.lower(),
        "region": req.region.upper(),
    }

    X_df = pd.DataFrame([features])

    start = time.perf_counter()
    try:
        proba = float(model.predict_proba(X_df)[0][1])
        pred = int(proba >= 0.5)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Erreur de prédiction : {exc}",
        ) from exc
    latency_ms = (time.perf_counter() - start) * 1000.0

    out: dict[str, Any] = {
        "request_id": req.request_id,
        "model_version": model_name,
        "prediction": pred,
        "probability": round(proba, 6),
        "latency_ms": round(latency_ms, 3),
        "features": features,
        "ts": int(time.time()),
    }

    log_prediction(out)
    return out