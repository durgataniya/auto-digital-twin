# train_model.py

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import joblib

CSV_PATH = "cardata.csv"
MODEL_PATH = "health_risk_model.pkl"

def build_labels(df, horizon_s=30.0):
    df = df.copy()
    df["future_health"] = df["engine_health"].shift(-int(horizon_s / (df["time_s"].diff().median() or 1)))
    df["future_health"].fillna(df["engine_health"].iloc[-1], inplace=True)
    df["at_risk_future"] = (df["future_health"] < 0.7).astype(int)
    return df

def main():
    df = pd.read_csv(CSV_PATH)
    df = build_labels(df)

    features = df[["speed_kmh", "fuel_percent", "engine_temp_c", "engine_health"]]
    labels = df["at_risk_future"]

    X_train, X_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.2, random_state=42, stratify=labels
    )

    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)

    y_pred = clf.predict(X_test)
    print(classification_report(y_test, y_pred))

    joblib.dump(clf, MODEL_PATH)
    print(f"Saved model to {MODEL_PATH}")

if __name__ == "__main__":
    main()
