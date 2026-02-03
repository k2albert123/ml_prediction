# Student Performance Predictor

An intelligent system to predict student performance based on study habits, sleep schedules, and other behavioral data. This project consists of a **Django Web Application** for real-time predictions and a **Jupyter Notebook** for model training and analysis.

## 🚀 Features

- **Predictive Model**: Random Forest Regressor trained on student behavioral data.
- **Intelligent Validation**: Detects physically impossible schedules ("Time Paradox") and warns about burnout or sleep deprivation.
- **Online Learning**: The web app automatically learns from new user data and retrains the model in the background.
- **User Playground**: Interactive notebook section for experimenting with model inputs.

## 📋 Prerequisites

Ensure you have Python installed. Install the required dependencies:

```bash
pip install pandas numpy scikit-learn django joblib matplotlib seaborn
```

## 1. 🌐 Using the Web Interface (Django)

The web application provides a user-friendly interface for making predictions and improving the model dynamically.

### How to Run:

1. Navigate to the Django project directory:
   ```bash
   cd django-ml-prediction
   ```
2. Start the development server:
   ```bash
   python manage.py runserver
   ```
3. Open your browser and go to:
   [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

### How it Works:

- Enter your daily **Study Hours**, **Sleep Hours**, etc.
- Click **"Predict"**.
- View your **Performance Index** and get intelligent feedback (e.g., "Critical Sleep Deprivation").
- **Auto-Retraining**: Every 10 valid predictions, the system automatically retrains the model with the new data to improve accuracy.

---

## 2. 📓 Using the Training Notebook

The Jupyter Notebook is used for data analysis, visualizing correlations, and training the model from scratch.

### Location:

`studentperformance/Model_Training.ipynb`

### How to Run:

1. Navigate to the notebook directory:
   ```bash
   cd studentperformance
   ```
2. Launch Jupyter Notebook or Jupyter Lab:
   ```bash
   jupyter notebook
   ```
3. Open `Model_Training.ipynb`.

### Features:

- **Run All Cells**: Executes the full data pipeline (Cleaning -> Training -> Evaluation).
- **User Playground**: Scroll to the **bottom of the notebook** to find the interactive "User Playground". Change the variables (`my_study_hours`, etc.) and run the cell to see instant predictions without the web UI.

```python
# Example Usage in Playground
my_study_hours = 8
my_sleep_hours = 7
# ... Run cell to predict results
```

## 📂 Project Structure

- `django-ml-prediction/`: Main Web Application.
  - `performance/`: App handling predictions and logic.
  - `dataset.csv`: Live dataset updated by user inputs.
- `studentperformance/`: Data Science environment.
  - `Model_Training.ipynb`: Main training logic and playground.
  - `StudentPerformance.csv`: Base dataset.
  - `student_performance_model.pkl`: Serialized model file.
