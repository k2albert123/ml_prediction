#!/usr/bin/env python
"""
Setup script to migrate from SQLite to PostgreSQL
"""
import os
import sys
import django
from django.core.management import execute_from_command_line

def setup_postgres():
    """Setup PostgreSQL database and migrate data"""
    print("Setting up PostgreSQL database...")
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_ml.settings')
    django.setup()
    
    try:
        # Create migrations
        print("Creating migrations...")
        execute_from_command_line(['manage.py', 'makemigrations'])
        
        # Run migrations
        print("Running migrations...")
        execute_from_command_line(['manage.py', 'migrate'])
        
        print("PostgreSQL setup complete!")
        print("\nNext steps:")
        print("1. Install PostgreSQL if not already installed")
        print("2. Create a database named 'student_ml_db'")
        print("3. Update your .env file with database credentials")
        print("4. Run: python manage.py createsuperuser (if needed)")
        
    except Exception as e:
        print(f"Error during setup: {e}")
        sys.exit(1)

if __name__ == '__main__':
    setup_postgres()