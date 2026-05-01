import csv
import os
import shutil
from datetime import datetime

def get_filepath(folder, filename):
    """Utility to get absolute paths for our data files"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, 'data', folder, filename)

def clean_customers():
    raw_path = get_filepath('raw', 'customers.csv')
    processed_path = get_filepath('processed', 'customers_cleaned.csv')
    
    with open(raw_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        customers = list(reader)
        
    cleaned = []
    seen_ids = set()
    
    for row in customers:
        c_id = row['customer_id']
        
        # 1. Remove duplicates: If we already saw this ID, skip it
        if c_id in seen_ids:
            continue
        seen_ids.add(c_id)
        
        # 2. Fix emails: Lowercase everything, fix double dots like '..' to '.'
        email = row['email'].lower().replace('..', '.')
        
        # 3. Handle missing values: Fill empty regions with 'Unknown'
        region = row['region'].strip() if row['region'] else 'Unknown'
        
        # 4. Normalize text: Ensure names are properly capitalized
        name = row['name'].strip().title()
        
        cleaned.append({
            'customer_id': c_id,
            'name': name,
            'email': email,
            'signup_date': row['signup_date'],
            'region': region
        })
        
    # Save cleaned data
    with open(processed_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['customer_id', 'name', 'email', 'signup_date', 'region'])
        writer.writeheader()
        writer.writerows(cleaned)

def parse_date(date_str):
    """Helper function to parse mixed date formats into YYYY-MM-DD"""
    if not date_str:
        return ''
    
    # We generated 3 different formats in our raw data
    formats = ('%Y-%m-%d', '%m/%d/%Y', '%d-%m-%Y')
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).strftime('%Y-%m-%d')
        except ValueError:
            pass
            
    return date_str # Fallback if no format matched

def clean_orders():
    raw_path = get_filepath('raw', 'orders.csv')
    processed_path = get_filepath('processed', 'orders_cleaned.csv')
    
    with open(raw_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        orders = list(reader)
        
    cleaned = []
    for row in orders:
        # 1. Handle missing amount by setting to 0.0
        amount = row['amount'].strip()
        amount = float(amount) if amount else 0.0
        
        # 2. Parse dates to a standard YYYY-MM-DD format
        order_date = parse_date(row['order_date'])
        
        # 3. Normalize status to lowercase
        status = row['status'].strip().lower()
        if not status:
            status = 'unknown' # Handle missing status
            
        cleaned.append({
            'order_id': row['order_id'],
            'customer_id': row['customer_id'],
            'product': row['product'],
            'amount': amount,
            'order_date': order_date,
            'status': status
        })
        
    with open(processed_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['order_id', 'customer_id', 'product', 'amount', 'order_date', 'status'])
        writer.writeheader()
        writer.writerows(cleaned)

def copy_products():
    """Copy products.csv as it does not need cleaning"""
    shutil.copy(get_filepath('raw', 'products.csv'), get_filepath('processed', 'products_cleaned.csv'))

if __name__ == '__main__':
    print("Starting data cleaning pipeline...")
    clean_customers()
    print("Customers cleaned.")
    clean_orders()
    print("Orders cleaned.")
    copy_products()
    print("Products copied.")
    print("Data cleaning complete. Files saved to data/processed/")
