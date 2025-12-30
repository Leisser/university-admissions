#!/bin/bash

# Restart Django server to pick up new environment variables

echo "🔄 Restarting Django server..."

# Kill any existing Django processes
pkill -f "python manage.py runserver"

# Wait a moment
sleep 2

# Start Django server
cd university
python manage.py runserver

echo "✅ Django server restarted!"

