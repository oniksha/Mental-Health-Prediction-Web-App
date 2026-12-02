import os
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

MODEL_PATH = Path(__file__).parent / "models" / "model.joblib"
COUNTRIES = {"India", "USA", "Canada", "Australia", "UK", "Germany", "Mexico", "Turkey", "France"}

app = FastAPI(title="Mental Health Signal API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


class Student(BaseModel):
    Age: int = Field(21, ge=15, le=40)
    Avg_Daily_Usage_Hours: float = Field(..., ge=0, le=16)
    Daily_Unlocks: int = Field(..., ge=0, le=500)
    Study_Hours: float = Field(..., ge=0, le=16)
    Physical_Activity_Hours: float = Field(..., ge=0, le=8)
    Sleep_Hours_Per_Night: float = Field(..., ge=0, le=14)
    Gender: str = "Female"
    Academic_Level: str = "Undergraduate"
    Most_Used_Platform: str = "Instagram"
    Purpose_Of_Use: str = "Entertainment"
    Stress_Level: str = "Medium"
    Country: str = "India"


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/predict")
def predict(s: Student):
    if model is None:
        raise HTTPException(503, "Model not found. Run: python backend/train.py data/students.csv")
    row = s.model_dump()
    country = row.pop("Country")
    row["Grouped_country"] = country if country in COUNTRIES else "Other"
    score = float(model.predict(pd.DataFrame([row]))[0])
    score = max(3.6, min(9.4, score))
    label = "Good wellbeing" if score >= 7.5 else "Moderate wellbeing" if score >= 6 else "Needs attention"
    return {"score": round(score, 2), "label": label,
            "disclaimer": "Educational estimate, not a clinical assessment."}
