"""Train the Random Forest pipeline -> backend/models/model.joblib

    python backend/train.py data/students.csv

Same preprocessing as the Project-II notebook: log1p+scale on Study_Hours,
scale on other numerics, ordinal Stress_Level, one-hot on categoricals.
IMPORTANT: the target (Mental_Health_Score) must NOT be among the input features.
"""
import sys
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, OrdinalEncoder, StandardScaler

TARGET = "Mental_Health_Score"
SKEWED = ["Study_Hours"]
PLAIN = ["Age", "Avg_Daily_Usage_Hours", "Daily_Unlocks", "Physical_Activity_Hours", "Sleep_Hours_Per_Night"]
ORD = ["Stress_Level"]
CAT = ["Gender", "Academic_Level", "Most_Used_Platform", "Purpose_Of_Use", "Grouped_country"]
TOP = ["Australia", "Canada", "France", "Germany", "India", "Mexico", "Turkey", "UK", "USA"]

path = sys.argv[1] if len(sys.argv) > 1 else "data/students.csv"
df = pd.read_csv(path)
if "Grouped_country" not in df.columns:
    df["Grouped_country"] = df["Country"].where(df["Country"].isin(TOP), "Other")
FEATURES = SKEWED + PLAIN + ORD + CAT
df = df.dropna(subset=FEATURES + [TARGET])

X, y = df[FEATURES], df[TARGET]          # target is NOT in X
assert TARGET not in X.columns
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)

pre = ColumnTransformer([
    ("skewed", Pipeline([("log", FunctionTransformer(np.log1p)), ("scale", StandardScaler())]), SKEWED),
    ("plain", Pipeline([("scale", StandardScaler())]), PLAIN),
    ("ordinal", OrdinalEncoder(categories=[["Low", "Medium", "High", "Very High"]]), ORD),
    ("onehot", OneHotEncoder(handle_unknown="ignore"), CAT),
])
model = Pipeline([("preprocessor", pre),
                  ("random_forest", RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=42, n_jobs=-1))])
model.fit(Xtr, ytr)

p = model.predict(Xte)
print(f"R2   : {r2_score(yte, p):.3f}")
print(f"MAE  : {mean_absolute_error(yte, p):.3f}")
print(f"RMSE : {np.sqrt(mean_squared_error(yte, p)):.3f}")
joblib.dump(model, "backend/models/model.joblib", compress=3)
print("Saved backend/models/model.joblib")
