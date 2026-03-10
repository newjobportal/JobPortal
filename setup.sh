#!/bin/bash
# ============================================================
# JobPortal Setup Script
# ============================================================

echo "Setting up JobPortal..."

# 1. Create virtual environment
python -m venv venv
source venv/bin/activate      # Linux/Mac
# venv\Scripts\activate       # Windows

# 2. Install dependencies
echo "Installing dependencies..."
pip install Django==4.2.7 Pillow==10.1.0
# pip install mysqlclient==2.2.0   # Uncomment for MySQL

# 3. Run migrations
echo "Setting up database..."
python manage.py makemigrations accounts
python manage.py makemigrations jobs
python manage.py migrate

# 4. Seed all 29 job categories
echo "Seeding job categories..."
python manage.py seed_categories

# 5. Create superuser
echo ""
echo "Create admin superuser:"
python manage.py createsuperuser

# 6. Run server
echo ""
echo "Setup complete! Starting server..."
echo "Open: http://127.0.0.1:8000"
python manage.py runserver
