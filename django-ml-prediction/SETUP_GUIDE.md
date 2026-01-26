# Student ML Performance Prediction

A Django web application with REST API for predicting student performance using machine learning.

## Features

- **Web Interface**: Modern, responsive HTML/CSS interface for predictions
- **REST API**: Full REST API for integration with other applications
- **ML Model**: RandomForestRegressor for accurate performance predictions
- **PostgreSQL**: Scalable database backend
- **Environment Configuration**: Easy setup with `.env` files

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
3. Configure `.env` file with your database credentials (see below)

### 3. Environment Configuration

Create a `.env` file in the project root with the following:

```bash
# Database Configuration
DB_NAME=student_ml_db
DB_USER=postgres
DB_PASSWORD=12589
DB_HOST=localhost
DB_PORT=5432

# Model Storage Configuration (optional)
# Leave empty to store in /performance/ directory
# Or specify an absolute path for external storage
MODEL_STORAGE_DIR=
```

### 4. Database Migration

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 6. Train the Model

The project includes a sample dataset (`performance/dataset.csv`). Train the model using:

```bash
python manage.py train_model
```

Or manually in the Django shell:

```bash
python manage.py shell
>>> from performance.train_model import train
>>> train()
```

### 7. Run the Development Server

```bash
python manage.py runserver
```

Then visit `http://localhost:8000/` to access the web interface.

## Web Interface

The application provides a modern web interface at the root URL (`/`) with:

- Input fields for student data:
  - Hours Studied per Week
  - Previous Scores (0-100)
  - Extracurricular Activities (checkbox)
  - Sleep Hours per Night
  - Sample Papers Practiced

- Real-time prediction display
- Contextual performance messages
- Responsive design for mobile and desktop

## API Usage

### Predict Performance

**POST** `/api/predict/`

Request body:

```json
{
  "hours_studied": 7.5,
  "previous_scores": 85,
  "extracurricular": true,
  "sleep_hours": 8,
  "sample_papers": 3
}
```

Response:

```json
{
  "predicted_performance_index": 78.45
}
```

## Model Storage

The ML model is stored as `model.pkl` in the performance directory by default.

- **Default location**: `performance/model.pkl`
- **Custom location**: Set `MODEL_STORAGE_DIR` environment variable to specify a custom path
- The system automatically creates the directory if it doesn't exist

## Project Structure

```
django-ml-prediction/
├── manage.py
├── requirements.txt
├── .env                          # Environment configuration
├── README.md
├── student_ml/                   # Main Django project
│   ├── settings.py              # Django settings
│   ├── urls.py                  # URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── performance/                  # ML application
│   ├── models.py                # Django models
│   ├── views.py                 # View functions
│   ├── urls.py                  # App URL patterns
│   ├── train_model.py           # Model training
│   ├── dataset.csv              # Sample dataset
│   ├── model.pkl                # Trained model (generated)
│   ├── templates/
│   │   └── performance/
│   │       └── index.html       # Web interface
│   ├── static/
│   │   └── performance/
│   │       ├── css/
│   │       │   └── style.css
│   │       └── js/
│   │           └── script.js
│   ├── management/
│   │   └── commands/
│   │       └── train_model.py   # Django management command
│   └── migrations/              # Database migrations
└── staticfiles/                 # Collected static files
```

## Development Commands

| Command                           | Description               |
| --------------------------------- | ------------------------- |
| `python manage.py runserver`      | Start development server  |
| `python manage.py train_model`    | Train the ML model        |
| `python manage.py migrate`        | Apply database migrations |
| `python manage.py makemigrations` | Create migrations         |
| `python manage.py shell`          | Django interactive shell  |
| `python manage.py admin`          | Create superuser          |

## Troubleshooting

### Model File Not Found Error

Ensure you've run `python manage.py train_model` to create the model file.

### Database Connection Error

Verify:

1. PostgreSQL is running
2. `.env` file has correct database credentials
3. Database `student_ml_db` exists

### Static Files Not Loading

Run `python manage.py collectstatic --noinput` to collect static files.

### Dataset Path Issues

Ensure `performance/dataset.csv` exists in the project. The path is automatically resolved relative to the app directory.

## Production Deployment

For production deployment:

1. Set `DEBUG = False` in `settings.py`
2. Configure `ALLOWED_HOSTS` with your domain
3. Use a production database (PostgreSQL recommended)
4. Use a production WSGI server (Gunicorn, uWSGI)
5. Configure static file serving (whitenoise, nginx)
6. Set environment variables securely

## License

MIT License
