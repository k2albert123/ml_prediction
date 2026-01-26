# Student ML Performance Prediction

A Django REST API for predicting student performance using machine learning.

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. PostgreSQL Setup

1. Install PostgreSQL on your system
2. Create a database:
   ```sql
   CREATE DATABASE student_ml_db;
   ```
3. Copy `.env.example` to `.env` and update with your database credentials

### 3. Environment Configuration

Create a `.env` file with your database settings:

```bash
DB_NAME=student_ml_db
DB_USER=your_postgres_user
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432

# Optional: Specify custom model storage directory
# MODEL_STORAGE_DIR=/path/to/external/storage
```

### 4. Database Migration

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Train the Model

```bash
python manage.py shell
>>> from performance.train_model import train
>>> train()
```

### 6. Run the Server

```bash
python manage.py runserver
```

## Model Storage

The ML model is stored in the `/performance/` directory by default. To store it outside the repository:

1. Set the `MODEL_STORAGE_DIR` environment variable to your desired path
2. The system will automatically create the directory if it doesn't exist
3. Retrain the model after changing the storage location

## API Usage

### Predict Performance

**POST** `/api/predict/`

```json
{
    "hours_studied": 7,
    "previous_scores": 85,
    "extracurricular": true,
    "sleep_hours": 8,
    "sample_papers": 3
}
```

**Response:**
```json
{
    "predicted_performance_index": 78.45
}
```

## Migration from SQLite

If you're migrating from SQLite, your existing `db.sqlite3` file will no longer be used. You'll need to:

1. Export any important data from SQLite
2. Set up PostgreSQL as described above
3. Re-import your data or recreate it as needed