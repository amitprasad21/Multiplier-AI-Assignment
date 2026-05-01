import pandas as pd
import argparse
from pathlib import Path

# Config
parser = argparse.ArgumentParser(description='Analyze cleaned data.')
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

def analyze():
    customers = load_csv(PROC_DIR / 'customers_clean.csv')
    orders = load_csv(PROC_DIR / 'orders_clean.csv')
    products = load_csv(RAW_DIR / 'products.csv')

    # 2.1 Merging
    # Left-join orders_clean onto customers_clean on customer_id
    orders_with_customers = pd.merge(orders, customers, on='customer_id', how='left', indicator='_merge_cust')
    unmatched_customers = (orders_with_customers['_merge_cust'] == 'left_only').sum()
    orders_with_customers = orders_with_customers.drop(columns=['_merge_cust'])

    # match on product to product_name
    full_data = pd.merge(orders_with_customers, products, left_on='product', right_on='product_name', how='left', indicator='_merge_prod')
    unmatched_products = (full_data['_merge_prod'] == 'left_only').sum()
    full_data = full_data.drop(columns=['_merge_prod'])

    print(f"Order rows with no matching customer: {unmatched_customers}")
    print(f"Order rows with no matching product: {unmatched_products}")

    # 2.2 Analysis Tasks
    completed_orders = full_data[full_data['status'] == 'completed'].copy()
    
    # Monthly Revenue Trend
    monthly_revenue = completed_orders.groupby('order_year_month')['amount'].sum().reset_index()
    monthly_revenue.rename(columns={'amount': 'total_revenue'}, inplace=True)
    # Filter out NaT year_month if any
    monthly_revenue = monthly_revenue[monthly_revenue['order_year_month'] != 'NaT']
    monthly_revenue.to_csv(PROC_DIR / 'monthly_revenue.csv', index=False)

    # Top Customers
    top_cust = completed_orders.groupby(['customer_id', 'name', 'region'])['amount'].sum().reset_index()
    top_cust.rename(columns={'amount': 'total_spend'}, inplace=True)
    top_cust = top_cust.sort_values('total_spend', ascending=False).head(10)
    
    # Churn Indicator
    completed_orders['order_date'] = pd.to_datetime(completed_orders['order_date'])
    latest_date = completed_orders['order_date'].max()
    
    # Get latest order date per customer (only considering completed orders)
    last_order_dates = completed_orders.groupby('customer_id')['order_date'].max().reset_index()
    last_order_dates['days_since_last'] = (latest_date - last_order_dates['order_date']).dt.days
    last_order_dates['churned'] = last_order_dates['days_since_last'] > 90
    
    top_customers_out = pd.merge(top_cust, last_order_dates[['customer_id', 'churned']], on='customer_id', how='left')
    top_customers_out.to_csv(PROC_DIR / 'top_customers.csv', index=False)

    # Category Performance
    cat_perf = full_data.groupby('category').agg(
        total_revenue=('amount', 'sum'),
        average_order_value=('amount', 'mean'),
        number_of_orders=('order_id', 'count')
    ).reset_index()
    # Round metrics
    cat_perf['total_revenue'] = cat_perf['total_revenue'].round(2)
    cat_perf['average_order_value'] = cat_perf['average_order_value'].round(2)
    cat_perf.to_csv(PROC_DIR / 'category_performance.csv', index=False)

    # Regional Analysis
    reg_analysis = full_data.groupby('region').agg(
        number_of_customers=('customer_id', 'nunique'),
        number_of_orders=('order_id', 'count'),
        total_revenue=('amount', 'sum')
    ).reset_index()
    reg_analysis['average_revenue_per_customer'] = (reg_analysis['total_revenue'] / reg_analysis['number_of_customers']).round(2)
    reg_analysis['total_revenue'] = reg_analysis['total_revenue'].round(2)
    reg_analysis.to_csv(PROC_DIR / 'regional_analysis.csv', index=False)

    print("Data merging and analysis complete. Output files saved to data/processed.")

if __name__ == '__main__':
    args, _ = parser.parse_known_args()
    RAW_DIR = Path(__file__).parent.parent / args.raw_dir
    PROC_DIR = Path(__file__).parent.parent / args.proc_dir
    analyze()
