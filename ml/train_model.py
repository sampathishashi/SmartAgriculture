"""Train + compare crop recommendation models, save the best as crop_model.pkl.  Run from the ml/ folder: python train_model.py"""
import os, json, joblib, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, classification_report, confusion_matrix
FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
real, demo = "datasets/Crop_recommendation.csv", "datasets/demo_crop_data.csv"
if not os.path.exists(real) and not os.path.exists(demo):
    import make_demo_dataset
path = real if os.path.exists(real) else demo
print("Dataset:", path, "(REAL)" if path == real else "(SYNTHETIC DEMO - do not report its accuracy as real-world accuracy)")
df = pd.read_csv(path).drop_duplicates().dropna()
X, y = df[FEATURES], df["label"].str.strip().str.title()
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)   # 80/20 split
models = {"Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
          "Decision Tree": DecisionTreeClassifier(random_state=42),
          "SVM": make_pipeline(StandardScaler(), SVC(probability=True, random_state=42)),
          "KNN": make_pipeline(StandardScaler(), KNeighborsClassifier())}
try:
    from xgboost import XGBClassifier; from sklearn.preprocessing import LabelEncoder
    # XGBoost needs numeric labels; skipped from auto-selection to keep predict.py simple. Add if you need it for the report.
except ImportError: pass
res = {}
for n, m in models.items():
    m.fit(Xtr, ytr); p = m.predict(Xte); pr, rc, f1, _ = precision_recall_fscore_support(yte, p, average="weighted", zero_division=0)
    res[n] = {"accuracy": round(accuracy_score(yte, p), 4), "precision": round(pr, 4), "recall": round(rc, 4), "f1": round(f1, 4)}
    print(f"{n:15s}", res[n])
best = max(res, key=lambda k: res[k]["f1"]); print("Best:", best)
bp = models[best].predict(Xte)
print(classification_report(yte, bp, zero_division=0)); print("Confusion matrix:\n", confusion_matrix(yte, bp))
joblib.dump(models[best], "crop_model.pkl")
json.dump({"dataset": path, "real_dataset": path == real, "best": best, "results": res}, open("model_report.json", "w"), indent=2)
