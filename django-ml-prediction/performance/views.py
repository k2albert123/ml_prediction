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
    
    # Server-side validation
    try:
        hours_studied = float(data.get('hours_studied', 0))
        previous_scores = float(data.get('previous_scores', 0))
        sleep_hours = float(data.get('sleep_hours', 0))
        sample_papers = float(data.get('sample_papers', 0))
        
        if not (0 <= hours_studied <= 100):
            return Response({'error': 'Hours studied must be between 0 and 100'}, status=400)
        if not (0 <= previous_scores <= 100):
            return Response({'error': 'Previous scores must be between 0 and 100'}, status=400)
        if not (0 <= sleep_hours <= 12):
            return Response({'error': 'Sleep hours must be between 0 and 12'}, status=400)
        if not (0 <= sample_papers <= 10):
            return Response({'error': 'Sample papers must be between 0 and 10'}, status=400)
            
    except (ValueError, TypeError):
        return Response({'error': 'Invalid input data type'}, status=400)

    features = np.array([[
        hours_studied,
        previous_scores,
        1 if data.get('extracurricular') else 0,
        sleep_hours,
        sample_papers,
    ]])
    prediction = model.predict(features)[0]
    return Response({
        'predicted_performance_index': round(float(prediction), 2)
    })