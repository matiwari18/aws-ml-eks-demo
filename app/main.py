from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .model import predict


class PredictRequest(BaseModel):
    features: list[float] = Field(..., description="Iris features: [sepal_len, sepal_wid, petal_len, petal_wid]")


app = FastAPI(title="ML Demo (Iris)", version="0.1.0")


@app.get("/")
def root():
    return {"name": "ml-demo", "docs": "/docs", "health": "/healthz"}


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.post("/predict")
def predict_endpoint(req: PredictRequest):
    try:
        p = predict(req.features)
        return {
            "class_name": p.class_name,
            "class_index": p.class_index,
            "probabilities": p.probabilities,
            "classes": p.classes,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

