import joblib
import numpy as np
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings
from django.shortcuts import render
import os

# Load model from configured path
model_path = settings.MODEL_FILE_PATH
if os.path.exists(model_path):
    model = joblib.load(model_path)
else:
    model = None
    print(f"Warning: Model file not found at {model_path}")

def index(request):
    """Render the main HTML interface"""
    return render(request, 'performance/index.html')

@api_view(['POST'])
def predict_performance(request):
    if model is None:
        return Response({
            'error': 'Model not available. Please train the model first.'
        }, status=500)
    
    data = request.data
    features = np.array([[
        data['hours_studied'],
        data['previous_scores'],
        1 if data['extracurricular'] else 0,
        data['sleep_hours'],
        data['sample_papers'],
    ]])
    prediction = model.predict(features)[0]
    return Response({
        'predicted_performance_index': round(float(prediction), 2)
    })