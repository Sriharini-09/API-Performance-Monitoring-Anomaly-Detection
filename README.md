API Performance Monitoring & Anomaly Detection

A Python-based application that monitors 8 REST APIs, detects HTTP failures, connection timeouts and response-time anomalies, and displays monitoring results through a Streamlit dashboard.

Features

Monitors 8 REST APIs.

Automated health checks every 60 seconds.

Detects HTTP errors and connection timeouts.

Analyzes response times to identify anomalies.

Stores monitoring results in SQLite.

Displays API status and performance through Streamlit.

Technologies Used

Python, FastAPI, Streamlit, Requests, APScheduler, SQLite, Pandas, NumPy, Pytest.

Run Locally

Install dependencies:

pip install -r requirements.txt

Start FastAPI:

uvicorn api:api --reload

Start Streamlit dashboard in another terminal:

streamlit run dashboard.py

FastAPI documentation:

http://127.0.0.1:8000/docs

Testing

pytest

Author

Sri Harini S

GitHub: https://github.com/Sriharini-09
