#!/bin/bash
python -m flask --app run.py db upgrade
exec gunicorn --bind=0.0.0.0:${PORT:-8000} --workers=2 --timeout=120 run:app
