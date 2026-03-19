"""
Standalone prediction script — useful for testing outside the backend.
Usage:
    python ml/predict.py
"""
import joblib
import pandas as pd
import os

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

def load_models():
    clf = joblib.load(os.path.join(MODEL_DIR, "classifier.pkl"))
    reg = joblib.load(os.path.join(MODEL_DIR, "regressor.pkl"))
    return clf, reg

def predict(sample: dict) -> dict:
    clf, reg = load_models()
    df = pd.DataFrame([sample])

    from sklearn.preprocessing import LabelEncoder
    le = LabelEncoder()
    for col in ['Carrier Code', 'Destination Airport', 'TimeOfDay', 'Season']:
        df[col] = le.fit_transform(df[col].astype(str))

    from preprocess import FEATURE_COLS
    X = df[FEATURE_COLS]

    is_delayed    = bool(clf.predict(X)[0])
    proba         = clf.predict_proba(X)[0]
    confidence    = float(max(proba))
    delay_minutes = float(reg.predict(X)[0]) if is_delayed else None

    return {
        "is_delayed":    is_delayed,
        "status":        "DELAYED" if is_delayed else "ON-TIME",
        "delay_minutes": round(delay_minutes, 1) if delay_minutes else None,
        "confidence":    round(confidence * 100, 1),
    }


if __name__ == "__main__":
    # Example: Tuesday morning in January, mild weather
    sample = {
        'Carrier Code':                 'AA',
        'Destination Airport':          'JFK',
        'TimeOfDay':                    'Morning',
        'Season':                       'Winter',
        'Month':                        1,
        'DayOfWeek':                    1,
        'DayOfMonth':                   14,
        'IsWeekend':                    0,
        'DepHour':                      8,
        'BadWeather':                   0,
        'HourlyDryBulbTemperature':     35,
        'HourlyDewPointTemperature':    28,
        'HourlyRelativeHumidity':       70,
        'HourlyPrecipitation':           0.0,
        'HourlyVisibility':              9.0,
        'HourlyWindSpeed':              12,
        'HourlyWindDirection':         270,
        'HourlyWindGustSpeed':          18,
        'HourlyStationPressure':      1011.4,
        'HourlySeaLevelPressure':     1012.4,
        'HourlyAltimeterSetting':       30.0,
        'HourlyWetBulbTemperature':     32,
    }

    result = predict(sample)
    print(f"\nFlight Prediction:")
    print(f"  Status     : {result['status']}")
    print(f"  Confidence : {result['confidence']}%")
    if result['delay_minutes']:
        print(f"  Est. Delay : {result['delay_minutes']} minutes")