#!/bin/bash

echo "Starting Anonymous Real-Time Chat Application..."
echo ""

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -q -r requirements.txt

if [ ! -f "db.sqlite3" ]; then
    echo "Running migrations..."
    python manage.py migrate
fi

echo ""
echo "Starting development server..."
echo "Visit http://localhost:8000/ to use the chat application"
echo ""
python manage.py runserver
