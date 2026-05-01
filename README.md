# Analytics Dashboard Fullstack Project

A complete end-to-end data pipeline and web dashboard. 

This project ingests raw CSVs, cleans them using Python (Pandas), derives business insights, and serves the data via a FastAPI backend to a fully responsive, vanilla HTML/JS frontend dashboard.

## 📂 Project Structure

- `data/raw/`: Raw, uncleaned dataset CSVs.
- `data/processed/`: Cleaned and analyzed CSVs ready for the API.
- `scripts/`: Python scripts for data generation, cleaning, and analysis.
- `backend/`: FastAPI application serving the processed data.
- `frontend/`: Vanilla HTML/CSS/JS dashboard.
- `docker/` & `docker-compose.yml`: Containerization setup.
- `tests/`: Pytest unit tests for the data cleaning logic.

---

## 🚀 Setup Instructions

### 1. Install Dependencies
You need Python 3.9+ installed.
```bash
pip install -r backend/requirements.txt
pip install pytest pandas
```

### 2. Generate and Clean Data
Run the scripts in order to build the data pipeline:
```bash
# 1. Generate realistic raw data with deliberate inconsistencies
python scripts/generate_data.py

# 2. Clean the data (fixes dates, removes duplicates, handles nulls)
python scripts/clean_data.py

# 3. Analyze data and extract insights into specific CSVs
python scripts/analyze.py
```

### 3. Run Unit Tests (Bonus)
Ensure the data cleaning utility functions are working properly:
```bash
pytest tests/
```

---

## 🏃 Running the Application

### Option A: Local Development (Native)
Start the FastAPI backend:
```bash
uvicorn backend.app.main:app --reload
```
Then, open the `frontend/index.html` file in your browser, or start a local HTTP server:
```bash
python -m http.server 5500 -d frontend
```
Navigate to `http://localhost:5500`

### Option B: Dockerized Backend (Bonus)
This project uses Docker with a **bind-mount**, meaning the container serves your local `data/processed` folder. If you rerun the analysis scripts, the Docker container instantly sees the new data!

1. Build and start the backend container:
```bash
docker-compose up --build
```
2. The API will be available at `http://127.0.0.1:8000`. 
3. Open `frontend/index.html` in your browser as usual.

---

## ✨ Features Implemented
- **Pandas Data Pipeline**: Full end-to-end cleaning and merging.
- **REST API**: FastAPI with CORS enabled.
- **Responsive Dashboard**: Works on Desktop (1280px) and Mobile (375px).
- **Date Filter & Live Search**: Built-in interactive frontend capabilities.
- **Churn Detection**: Advanced logic checking if a user ordered in the last 90 days.
