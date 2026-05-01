from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import os

app = FastAPI(title="Dashboard API")

# Setup CORS to allow our frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For production, you'd specify your exact frontend URL here
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def load_analysis_data():
    """Reads the pre-computed analysis JSON file"""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    filepath = os.path.join(base_dir, 'data', 'processed', 'analysis.json')
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

@app.get("/health")
def health_check():
    """Simple endpoint to verify the API is running"""
    return {"status": "ok", "message": "Backend API is running!"}

@app.get("/api/revenue")
def get_revenue():
    """Returns monthly revenue data"""
    data = load_analysis_data()
    return {"monthly_revenue": data.get("monthly_revenue", {})}

@app.get("/api/top-customers")
def get_top_customers():
    """Returns top 5 customers data"""
    data = load_analysis_data()
    return {"top_customers": data.get("top_customers", [])}

@app.get("/api/summary")
def get_summary():
    """Returns additional metrics for the dashboard"""
    data = load_analysis_data()
    return {
        "category_performance": data.get("category_performance", {}),
        "regional_analysis": data.get("regional_analysis", {}),
        "churned_customers_count": data.get("churned_customers_count", 0)
    }
