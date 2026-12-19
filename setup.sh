#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 -m venv venv
. venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
echo "Done. Start with: . venv/bin/activate && python manage.py runserver"
