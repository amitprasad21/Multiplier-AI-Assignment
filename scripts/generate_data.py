import csv
import random
import os
from datetime import datetime, timedelta

def get_filepath(filename):
    """Ensures path is correct regardless of where script is run from"""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, 'data', 'raw', filename)

def generate_customers(num_rows=800):
    regions = ['North', 'South', 'East', 'West', 'Central']
    first_names = ['John', 'Jane', 'Alex', 'Emily', 'Chris', 'Katie', 'Mike', 'Sarah', 'David', 'Laura']
    last_names = ['Smith', 'Doe', 'Johnson', 'Brown', 'Davis', 'Miller', 'Wilson', 'Moore', 'Taylor', 'Anderson']
    domains = ['example.com', 'test.org', 'demo.net', 'mail.com', 'inconsistent..email@com', 'MISSING']

    customers = []
    
    for i in range(num_rows):
        customer_id = f"CUST-{1000 + i}"
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        
        # Introduce inconsistent emails and missing values
        email_domain = random.choice(domains)
        if email_domain == 'MISSING':
            email = ''
        elif 'inconsistent' in email_domain:
            email = f"{name.replace(' ', '')}@{email_domain}"
        else:
            email = f"{name.replace(' ', '').lower()}@{email_domain}"
            
        signup_date = (datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365))).strftime('%Y-%m-%d')
        region = random.choice(regions) if random.random() > 0.05 else '' # 5% missing region

        customers.append([customer_id, name, email, signup_date, region])
        
        # Introduce duplicate records (about 5% chance)
        if random.random() < 0.05:
            customers.append([customer_id, name, email, signup_date, region])
            
    with open(get_filepath('customers.csv'), 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['customer_id', 'name', 'email', 'signup_date', 'region'])
        writer.writerows(customers)
        
    return [c[0] for c in customers]

def generate_products():
    products = [
        ('Laptop Pro', 'Electronics', 1200.00),
        ('Smartphone X', 'Electronics', 800.00),
        ('Wireless Earbuds', 'Electronics', 150.00),
        ('Office Chair', 'Furniture', 200.00),
        ('Standing Desk', 'Furniture', 500.00),
        ('Coffee Maker', 'Appliances', 100.00),
        ('Blender', 'Appliances', 80.00),
        ('Running Shoes', 'Apparel', 120.00),
        ('Yoga Mat', 'Apparel', 30.00),
        ('Water Bottle', 'Accessories', 25.00)
    ]
    
    with open(get_filepath('products.csv'), 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['product_name', 'category', 'price'])
        writer.writerows(products)
        
    return products

def generate_orders(customer_ids, products, num_rows=1000):
    statuses = ['completed', 'Completed', 'COMPLETED', 'pending', 'Pending', 'cancelled', 'Cancelled']
    
    orders = []
    for i in range(num_rows):
        order_id = f"ORD-{5000 + i}"
        customer_id = random.choice(customer_ids)
        
        selected_product = random.choice(products)
        product_name = selected_product[0]
        
        # Introduce missing amounts
        amount = selected_product[2] if random.random() > 0.05 else ''
        
        # Introduce mixed date formats
        order_date_obj = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365))
        if random.random() < 0.3:
            order_date = order_date_obj.strftime('%m/%d/%Y')
        elif random.random() < 0.6:
            order_date = order_date_obj.strftime('%d-%m-%Y')
        else:
            order_date = order_date_obj.strftime('%Y-%m-%d')
            
        status = random.choice(statuses) if random.random() > 0.05 else '' # missing status
        
        orders.append([order_id, customer_id, product_name, amount, order_date, status])
        
    with open(get_filepath('orders.csv'), 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['order_id', 'customer_id', 'product', 'amount', 'order_date', 'status'])
        writer.writerows(orders)

if __name__ == '__main__':
    print("Generating raw data...")
    customer_ids = generate_customers(600)
    products = generate_products()
    generate_orders(customer_ids, products, 1000)
    print("Raw data generated successfully in data/raw/")
