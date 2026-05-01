import csv
import json
import os
from collections import defaultdict
from datetime import datetime

def get_filepath(folder, filename):
    """Utility to get absolute paths for our data files"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, 'data', folder, filename)

def run_analysis():
    # 1. Load Cleaned Data
    with open(get_filepath('processed', 'customers_cleaned.csv'), 'r', encoding='utf-8') as f:
        customers = {row['customer_id']: row for row in csv.DictReader(f)}
        
    with open(get_filepath('processed', 'products_cleaned.csv'), 'r', encoding='utf-8') as f:
        products = {row['product_name']: row for row in csv.DictReader(f)}
        
    with open(get_filepath('processed', 'orders_cleaned.csv'), 'r', encoding='utf-8') as f:
        orders = list(csv.DictReader(f))
        
    # 2. Initialize Metrics
    monthly_revenue = defaultdict(float)
    customer_spent = defaultdict(float)
    category_perf = defaultdict(float)
    regional_perf = defaultdict(float)
    
    # For churn detection
    customer_last_order = {}
    max_date = datetime(2020, 1, 1) # to find the newest order date across all orders
    
    # 3. Merge and Compute
    for o in orders:
        if o['status'] == 'cancelled' or o['status'] == 'unknown':
            continue # We only want to analyze successful orders
            
        c_id = o['customer_id']
        amount = float(o['amount'])
        p_name = o['product']
        o_date_str = o['order_date']
        
        # Monthly Revenue
        if o_date_str:
            month = o_date_str[:7] # Get 'YYYY-MM'
            monthly_revenue[month] += amount
            
            # Track max date for churn logic
            o_date = datetime.strptime(o_date_str, '%Y-%m-%d')
            if o_date > max_date:
                max_date = o_date
                
            # Track customer's most recent order
            if c_id not in customer_last_order or o_date > customer_last_order[c_id]:
                customer_last_order[c_id] = o_date
                
        # Top Customers
        customer_spent[c_id] += amount
        
        # Category Performance
        cat = products.get(p_name, {}).get('category', 'Unknown')
        category_perf[cat] += amount
        
        # Regional Analysis
        region = customers.get(c_id, {}).get('region', 'Unknown')
        regional_perf[region] += amount

    # 4. Final Processing & Sorting
    
    # Sort monthly revenue chronologically
    monthly_revenue = dict(sorted(monthly_revenue.items()))
    
    # Identify Top 5 Customers
    top_customers = sorted(customer_spent.items(), key=lambda x: x[1], reverse=True)[:5]
    top_customers_detailed = [
        {
            "customer_id": cid,
            "name": customers.get(cid, {}).get('name', 'Unknown'),
            "total_spent": round(spent, 2)
        }
        for cid, spent in top_customers
    ]
    
    # Churn Detection: Find customers who haven't ordered in the last 180 days (relative to max_date)
    churned_customers = []
    for cid, last_order in customer_last_order.items():
        days_since_order = (max_date - last_order).days
        if days_since_order > 180:
            churned_customers.append(cid)
            
    # Sort dictionaries by highest value
    category_perf = {k: round(v, 2) for k, v in sorted(category_perf.items(), key=lambda x: x[1], reverse=True)}
    regional_perf = {k: round(v, 2) for k, v in sorted(regional_perf.items(), key=lambda x: x[1], reverse=True)}
    
    # 5. Save Outputs to JSON
    analysis_results = {
        "monthly_revenue": {k: round(v, 2) for k, v in monthly_revenue.items()},
        "top_customers": top_customers_detailed,
        "category_performance": category_perf,
        "regional_analysis": regional_perf,
        "churned_customers_count": len(churned_customers)
    }
    
    out_path = get_filepath('processed', 'analysis.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(analysis_results, f, indent=4)
        
if __name__ == '__main__':
    print("Running data analysis...")
    run_analysis()
    print("Analysis complete. Results saved to data/processed/analysis.json")
