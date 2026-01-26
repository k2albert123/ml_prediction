import pandas as pd
import os
from performance.models import StudentPerformance

def run():
    # Construct path to dataset relative to the app directory
    dataset_path = os.path.join(os.path.dirname(__file__), 'dataset.csv')
    df = pd.read_csv(dataset_path)
    for _, row in df.iterrows():
        StudentPerformance.objects.create(
            hours_studied=row['Hours Studied'],
            previous_scores=row['Previous Scores'],
            extracurricular=row['Extracurricular Activities'] == 'Yes',
            sleep_hours=row['Sleep Hours'],
            sample_papers=row['Sample Question Papers Practiced'],
            performance_index=row['Performance Index'],
        )