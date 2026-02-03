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
        
        if not (0 <= hours_studied <= 168):
            return Response({'error': 'Hours studied must be between 0 and 168'}, status=400)
        if not (0 <= previous_scores <= 100):
            return Response({'error': 'Previous scores must be between 0 and 100'}, status=400)
        if not (0 <= sleep_hours <= 12):
            return Response({'error': 'Sleep hours must be between 0 and 12'}, status=400)
        if not (0 <= sample_papers <= 100):
            return Response({'error': 'Sample papers must be between 0 and 100'}, status=400)
            
    except (ValueError, TypeError):
        return Response({'error': 'Invalid input data type'}, status=400)

    # ============================================
    # INTELLIGENT BIAS DETECTION & AUTO-CORRECTION
    # ============================================
    
    # Calculate physical limits
    weekly_sleep_hours = sleep_hours * 7  # Total sleep per week
    remaining_awake_hours = 168 - weekly_sleep_hours  # Hours available for everything else
    
    # A student needs ~2-3 hours/day for eating, hygiene, commute, etc.
    minimum_daily_life_hours = 2 * 7  # 14 hours per week
    max_realistic_study_hours = remaining_awake_hours - minimum_daily_life_hours
    
    # Check if study hours exceed what's physically possible
    if hours_studied > remaining_awake_hours:
        return Response({
            'error': (
                f"Impossible Input: You claimed {hours_studied:.0f} study hours/week "
                f"but with {sleep_hours:.0f}h sleep/night, you only have {remaining_awake_hours:.0f} "
                f"waking hours. Please provide realistic data."
            )
        }, status=400)
    
    # Check for borderline unrealistic (studying all waking hours)
    is_unrealistic = hours_studied > max_realistic_study_hours
    
    import pandas as pd
    features = pd.DataFrame([[
        hours_studied,
        previous_scores,
        1 if data.get('extracurricular') else 0,
        sleep_hours,
        sample_papers,
    ]], columns=['Hours Studied', 'Previous Scores', 'Extracurricular Activities', 'Sleep Hours', 'Sample Question Papers Practiced'])
    
    prediction = model.predict(features)[0]
    
    # ============================================
    # ANALYTICAL FEEDBACK GENERATION
    # ============================================
    
    feedback_message = ""
    status = "success"
    
    # Priority 1: Handle unrealistic (but technically possible) inputs
    if is_unrealistic:
        status = "warning"
        feedback_message = (
            f"⚠️ Unrealistic Schedule: Studying {hours_studied:.0f}h/week with {sleep_hours:.0f}h sleep "
            f"leaves almost no time for eating, commuting, or rest. Prediction may be optimistic."
        )
    # Priority 2: Health warnings
    elif sleep_hours < 5:
        status = "warning"
        feedback_message = "🚨 Critical Sleep Deprivation: Less than 5 hours of sleep severely impacts academic performance and health."
    elif hours_studied / 7 > 10 and sleep_hours < 6:
        status = "warning"
        feedback_message = "🔥 Burnout Risk: High study intensity with low sleep is unsustainable. Consider a balanced schedule."
    # Priority 3: Performance-based feedback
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
        feedback_message = "⚠️ Low performance predicted. Focus on regular study and better sleep."

    return Response({
        'predicted_performance_index': round(float(prediction), 2),
        'feedback_message': feedback_message,
        'status': status
    })
