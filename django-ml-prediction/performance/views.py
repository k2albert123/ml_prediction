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

    import pandas as pd
    features = pd.DataFrame([[
        hours_studied,
        previous_scores,
        1 if data.get('extracurricular') else 0,
        sleep_hours,
        sample_papers,
    ]], columns=['Hours Studied', 'Previous Scores', 'Extracurricular Activities', 'Sleep Hours', 'Sample Question Papers Practiced'])
    
    prediction = model.predict(features)[0]
    
    # Analytical Analysis & Feedback Generation
    avg_daily_study = hours_studied / 7
    total_dedicated_daily = avg_daily_study + sleep_hours
    
    feedback_message = ""
    status = "success"
    
    # Logic to generate analysis-based response
    if total_dedicated_daily > 24:
        status = "warning"
        feedback_message = "⏳ Time Paradox: Your claimed study and sleep hours exceed 24 hours in a day! Please provide realistic data."
    elif sleep_hours < 4:
        status = "warning"
        feedback_message = "🚨 Critical Sleep Deprivation: This level of sleep is dangerous for your health and academic focus."
    elif avg_daily_study > 14 and sleep_hours < 6:
        status = "warning"
        feedback_message = "🔥 Burnout Alert: High study hours with low sleep is a recipe for exhaustion. Balance is key!"
    elif prediction >= 90:
        feedback_message = "🌟 Excellent! You are on track for outstanding performance."
    elif prediction >= 75:
        feedback_message = "⭐ Great! Your current habits suggest strong performance."
    elif prediction >= 60:
        feedback_message = "✓ Good! You have a solid foundation, but there is room to grow."
    elif prediction >= 40:
        feedback_message = "→ Fair. Consider increasing your study hours or practice papers."
    else:
        status = "warning"
        feedback_message = "⚠️ Warning: Low performance predicted. We recommend focusing on regular study and better sleep."

    return Response({
        'predicted_performance_index': round(float(prediction), 2),
        'feedback_message': feedback_message,
        'status': status
    })