from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import pathlib

app = FastAPI(title="Dashboard API")

# Allow Frontend to communicate with Backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA = pathlib.Path(__file__).parent.parent.parent / 'data' / 'processed'

def load_data(filename):
    filepath = DATA / filename
    try:
        df = pd.read_csv(filepath)
        # Replace NaN with None so FastAPI/JSON serialization doesn't fail
        df = df.where(pd.notnull(df), None)
        return df.to_dict(orient='records')
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f'Data not found for {filename}')

@app.get("/health")
def health_check():
    """Simple endpoint to verify the API is running"""
    return {"status": "ok"}

@app.get("/api/revenue")
def get_revenue():
    return load_data('monthly_revenue.csv')

@app.get("/api/top-customers")
def get_top_customers():
    return load_data('top_customers.csv')

@app.get("/api/categories")
def get_categories():
    return load_data('category_performance.csv')

@app.get("/api/regions")
def get_regions():
    return load_data('regional_analysis.csv')
