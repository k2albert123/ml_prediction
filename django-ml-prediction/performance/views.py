import joblib
import numpy as np
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings
from django.shortcuts import render
import os
import threading

# Load model from configured path
model_path = settings.MODEL_FILE_PATH
model_lock = threading.Lock()

def load_model():
    """Load or reload the model from disk"""
    global model
    if os.path.exists(model_path):
        with model_lock:
            model = joblib.load(model_path)
        return True
    return False

if os.path.exists(model_path):
    model = joblib.load(model_path)
else:
    model = None
    print(f"Warning: Model file not found at {model_path}")

# Counter for new inputs since last training
RETRAIN_THRESHOLD = 10
counter_file = os.path.join(os.path.dirname(__file__), 'input_counter.txt')

def get_input_count():
    """Get current input count"""
    if os.path.exists(counter_file):
        with open(counter_file, 'r') as f:
            return int(f.read().strip() or 0)
    return 0

def increment_input_count():
    """Increment and return new count"""
    count = get_input_count() + 1
    with open(counter_file, 'w') as f:
        f.write(str(count))
    return count

def reset_input_count():
    """Reset counter after retraining"""
    with open(counter_file, 'w') as f:
        f.write('0')

def save_to_dataset(hours_studied, previous_scores, extracurricular, sleep_hours, sample_papers, performance_index):
    """Append new data to dataset.csv"""
    dataset_path = os.path.join(os.path.dirname(__file__), 'dataset.csv')
    extracurricular_str = 'Yes' if extracurricular else 'No'
    new_row = f"{hours_studied},{previous_scores},{extracurricular_str},{sleep_hours},{sample_papers},{performance_index}\n"
    
    with open(dataset_path, 'a') as f:
        f.write(new_row)

def retrain_model_background():
    """Retrain the model in a background thread"""
    from performance.train_model import train
    try:
        train()
        load_model()
        reset_input_count()
        print("✅ Model retrained successfully with new data!")
    except Exception as e:
        print(f"❌ Retraining failed: {e}")

def index(request):
    """Render the main HTML interface"""
    return render(request, 'performance/index.html')

@api_view(['POST'])
def predict_performance(request):
    global model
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
        
        if not (0 <= hours_studied <= 24):
            return Response({'error': 'Hours studied must be between 0 and 24'}, status=400)
        if not (0 <= previous_scores <= 100):
            return Response({'error': 'Previous scores must be between 0 and 100'}, status=400)
        if not (0 <= sleep_hours <= 24):
            return Response({'error': 'Sleep hours must be between 0 and 24'}, status=400)
        if not (0 <= sample_papers <= 100):
            return Response({'error': 'Sample papers must be between 0 and 100'}, status=400)
            
    except (ValueError, TypeError):
        return Response({'error': 'Invalid input data type'}, status=400)

    # ============================================
    # INTELLIGENT BIAS DETECTION
    # ============================================
    
    # Calculate physical limits (daily basis)
    total_dedicated_hours = hours_studied + sleep_hours
    
    # A student needs ~2 hours/day for eating, hygiene, etc.
    minimum_life_hours = 2
    max_realistic_total = 24 - minimum_life_hours # 22 hours
    
    if total_dedicated_hours > 24:
        return Response({
            'error': (
                f"Impossible Input: Between studying ({hours_studied:.1f}h) and "
                f"sleeping ({sleep_hours:.1f}h), you've claimed {total_dedicated_hours:.1f} hours "
                f"in a single day. Please provide realistic data."
            )
        }, status=400)
    
    is_unrealistic = total_dedicated_hours > max_realistic_total
    
    import pandas as pd
    extracurricular = 1 if data.get('extracurricular') else 0
    features = pd.DataFrame([[
        hours_studied,
        previous_scores,
        extracurricular,
        sleep_hours,
        sample_papers,
    ]], columns=['Hours Studied', 'Previous Scores', 'Extracurricular Activities', 'Sleep Hours', 'Sample Question Papers Practiced'])
    
    with model_lock:
        prediction = model.predict(features)[0]
    
    # ============================================
    # SAVE TO DATASET & TRIGGER RETRAINING
    # ============================================
    
    # Only save realistic inputs
    if not is_unrealistic:
        save_to_dataset(
            hours_studied, previous_scores, extracurricular,
            sleep_hours, sample_papers, round(prediction, 2)
        )
        
        new_count = increment_input_count()
        if new_count >= RETRAIN_THRESHOLD:
            # Retrain in background to not block response
            thread = threading.Thread(target=retrain_model_background)
            thread.start()
    
    # ============================================
    # ANALYTICAL FEEDBACK GENERATION
    # ============================================
    
    feedback_message = ""
    status = "success"
    
    if is_unrealistic:
        status = "warning"
        feedback_message = (
            f"⚠️ Unrealistic Schedule: Dedicating {total_dedicated_hours:.1f}h/day to study and sleep "
            f"leaves less than 2 hours for eating, resting, or commuting. Prediction may be optimistic."
        )
    elif sleep_hours < 5:
        status = "warning"
        feedback_message = "🚨 Critical Sleep Deprivation: Less than 5 hours of sleep severely impacts academic performance and health."
    elif hours_studied > 12 and sleep_hours < 6:
        status = "warning"
        feedback_message = "🔥 Burnout Risk: Extremely high study hours with low sleep is unsustainable. Balance is key!"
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
