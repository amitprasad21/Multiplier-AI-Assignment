import pandas as pd
import numpy as np
import argparse
from pathlib import Path

# Config
parser = argparse.ArgumentParser(description='Clean raw data files.')
parser.add_argument('--raw-dir', type=str, default='data/raw', help='Directory containing raw CSVs')
parser.add_argument('--proc-dir', type=str, default='data/processed', help='Directory for processed CSVs')

RAW_DIR = Path(__file__).parent.parent / 'data' / 'raw'
PROC_DIR = Path(__file__).parent.parent / 'data' / 'processed'

def load_csv(filepath):
    try:
        return pd.read_csv(filepath)
    except FileNotFoundError:
        print(f"Error: File not found at {filepath}")
        raise
    except pd.errors.EmptyDataError:
        print(f"Error: File is empty at {filepath}")
        raise

def parse_date(val):
    if pd.isna(val):
        return pd.NaT
    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%m-%d-%Y'):
        try: 
            return pd.to_datetime(val, format=fmt)
        except: 
            pass
    return pd.NaT

def clean_customers():
    df = load_csv(RAW_DIR / 'customers.csv')
    initial_rows = len(df)
    initial_nulls = df.isnull().sum().to_dict()
    
    # Parse signup_date to datetime to keep the most recent
    df['signup_date'] = df['signup_date'].apply(parse_date)
    df = df.sort_values('signup_date', ascending=False)
    
    # 1.1 Remove duplicate rows based on customer_id
    df = df.drop_duplicates(subset=['customer_id'], keep='first')
    dups_removed = initial_rows - len(df)
    
    # Standardize email and flag validity
    df['email'] = df['email'].astype(str).str.lower().str.strip()
    df['is_valid_email'] = df['email'].apply(lambda x: isinstance(x, str) and '@' in x and '.' in x and x != 'nan')
    
    # Strip whitespace from name and region
    df['name'] = df['name'].astype(str).str.strip()
    df['region'] = df['region'].astype(str).str.strip()
    
    # Fill missing region with 'Unknown'
    df['region'] = df['region'].replace(['', 'nan', 'None'], 'Unknown')
    df['region'] = df['region'].fillna('Unknown')
    
    final_nulls = df.isnull().sum().to_dict()
    df.to_csv(PROC_DIR / 'customers_clean.csv', index=False)
    
    print("--- customers.csv Cleaning Report ---")
    print(f"Rows before: {initial_rows}, Rows after: {len(df)}")
    print(f"Duplicate rows removed: {dups_removed}")
    print(f"Nulls before: {initial_nulls}")
    print(f"Nulls after: {final_nulls}\n")

def clean_orders():
    df = load_csv(RAW_DIR / 'orders.csv')
    initial_rows = len(df)
    initial_nulls = df.isnull().sum().to_dict()
    
    # Drop rows where both customer_id and order_id are null
    df = df.dropna(subset=['customer_id', 'order_id'], how='all')
    
    # Fill missing amount with the median amount grouped by product
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    df['amount'] = df['amount'].fillna(df.groupby('product')['amount'].transform('median'))
    
    # Parse order_date
    df['order_date'] = df['order_date'].apply(parse_date)
    
    # Normalize status
    status_map = {'done': 'completed', 'canceled': 'cancelled'}
    df['status'] = df['status'].astype(str).str.lower().str.strip()
    df['status'] = df['status'].replace(status_map)
    valid_statuses = {'completed', 'pending', 'cancelled', 'refunded'}
    df['status'] = df['status'].apply(lambda x: x if x in valid_statuses else 'unknown')
    
    # Add order_year_month
    df['order_year_month'] = df['order_date'].dt.to_period('M').astype(str)
    
    final_nulls = df.isnull().sum().to_dict()
    df.to_csv(PROC_DIR / 'orders_clean.csv', index=False)
    
    print("--- orders.csv Cleaning Report ---")
    print(f"Rows before: {initial_rows}, Rows after: {len(df)}")
    print(f"Nulls before: {initial_nulls}")
    print(f"Nulls after: {final_nulls}\n")

if __name__ == '__main__':
    args, _ = parser.parse_known_args()
    RAW_DIR = Path(__file__).parent.parent / args.raw_dir
    PROC_DIR = Path(__file__).parent.parent / args.proc_dir
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    clean_customers()
    clean_orders()
