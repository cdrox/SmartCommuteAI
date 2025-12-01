import os
from flask import Flask, render_template, request, jsonify
import pickle
import numpy as np

# Optional: only needed if model file is missing
from sklearn.ensemble import RandomForestClassifier
import pandas as pd

app = Flask(__name__)

MODEL_PATH = "model/noshow_model.pkl"


def train_and_save_dummy_model():
    """
    Trains a quick dummy RandomForest model on random data
    and saves it to model/noshow_model.pkl
    """
    os.makedirs("model", exist_ok=True)

    # Dummy training dataset
    df = pd.DataFrame({
        "attendance_rate": np.random.uniform(0.5, 1.0, 500),
        "shift_time": np.random.choice([6, 14, 22], 500),
        "weather": np.random.choice([0, 1], 500),  # 0 = clear, 1 = rain
        "distance_km": np.random.uniform(2, 25, 500),
        "gender": np.random.choice([0, 1], 500),  # 0 = male, 1 = female
        "no_show": np.random.choice([0, 1], 500)
    })

    X = df.drop("no_show", axis=1)
    y = df["no_show"]

    model = RandomForestClassifier()
    model.fit(X, y)

    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)
    print("✅ Dummy model trained and saved at", MODEL_PATH)


def load_model():
    if not os.path.exists(MODEL_PATH):
        print("⚠️ Model not found. Training a dummy model...")
        train_and_save_dummy_model()

    with open(MODEL_PATH, "rb") as f:
        model_loaded = pickle.load(f)
    print("✅ Model loaded.")
    return model_loaded


model = load_model()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict_no_show", methods=["POST"])
def predict_no_show():
    data = request.json

    try:
        features = np.array([
            float(data["attendance_rate"]),
            int(data["shift_time"]),
            int(data["weather"]),
            float(data["distance_km"]),
            int(data["gender"])
        ]).reshape(1, -1)
    except Exception as e:
        return jsonify({"error": f"Invalid input: {e}"}), 400

    prediction = model.predict_proba(features)[0][1]

    return jsonify({
        "no_show_probability": round(float(prediction), 3)
    })


@app.route("/optimize_route", methods=["POST"])
def optimize_route():
    """
    Simple pooling + routing:
    - Sort by distance
    - Group them logically to simulate pooling
    - Add a simple rule for gender-based routing
    """
    payload = request.json
    employees = payload.get("employees", [])

    if not employees:
        return jsonify({"error": "No employees provided"}), 400

    # Sort by distance
    employees_sorted = sorted(employees, key=lambda e: e.get("distance_km", 0))

    # Very simple pooling: groups of 3
    pooled_routes = []
    current_route = []
    for emp in employees_sorted:
        current_route.append(emp)
        if len(current_route) == 3:
            pooled_routes.append(current_route)
            current_route = []
    if current_route:
        pooled_routes.append(current_route)

    # Add simple meta info
    routes_with_meta = []
    for idx, route in enumerate(pooled_routes, start=1):
        has_female = any(e.get("gender") == "F" for e in route)
        max_distance = max(e.get("distance_km", 0) for e in route)
        routes_with_meta.append({
            "route_id": f"Route-{idx}",
            "has_female_employee": has_female,
            "max_distance_km": round(max_distance, 1),
            "employees": route
        })

    return jsonify({"optimized_routes": routes_with_meta})


if __name__ == "__main__":
    # For Replit
    app.run(host="0.0.0.0", port=8000, debug=True)
