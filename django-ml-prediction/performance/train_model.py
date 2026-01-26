import pandas as pd
import joblib
import os
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from django.conf import settings

def train():
    # Construct path to dataset relative to the app directory
    dataset_path = os.path.join(os.path.dirname(__file__), 'dataset.csv')
    df = pd.read_csv(dataset_path)
    df['Extracurricular Activities'] = LabelEncoder().fit_transform(
        df['Extracurricular Activities']
    )
    X = df.drop('Performance Index', axis=1)
    y = df['Performance Index']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    model = RandomForestRegressor(n_estimators=200, random_state=42)
    model.fit(X_train, y_train)
    
    # Ensure the model storage directory exists
    os.makedirs(settings.MODEL_STORAGE_DIR, exist_ok=True)
    
    # Save model using the configured path
    joblib.dump(model, settings.MODEL_FILE_PATH)
    print(f"Model trained and saved to {settings.MODEL_FILE_PATH}")