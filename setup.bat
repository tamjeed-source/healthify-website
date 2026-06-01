@echo off
echo ==========================================
echo    Doctor Appointment Project Setup
echo ==========================================

echo [1/3] Creating Virtual Environment (venv)...
python -m venv venv

echo [2/3] Activating Virtual Environment...
call venv\Scripts\activate

echo [3/3] Upgrading Pip and Installing Requirements...
echo (This will fix the Pillow build error)
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

echo ==========================================
echo    Setup Complete!
echo    To start the server, run:
echo    python manage.py runserver
echo ==========================================
pause
