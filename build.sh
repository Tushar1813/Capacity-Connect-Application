#!/usr/bin/env bash
# Render Build Script for Capacity Connect LMS
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt

python manage.py collectstatic --noinput
python manage.py migrate --noinput
python seed_data.py
