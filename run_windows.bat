@echo off
echo Creating virtual environment...
python -m venv .venv
call .venv\Scripts\activate
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Starting QA Chatbot...
streamlit run app.py
pause
