import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
import os

fake = Faker('en_IN')  # Indian locale
random.seed(42)
Faker.seed(42)

os.makedirs('data', exist_ok=True)

print("Generating data... please wait")

# ── 1. CUSTOMERS ──────────────────────────────────────────────
NUM_CUSTOMERS = 5000
customers = []
for i in range(1, NUM_CUSTOMERS + 1):
    customers.append({
        'customer_id': i,
        'first_name': fake.first_name(),
        'last_name': fake.last_name(),
        'email': fake.email(),
        'phone': fake.phone_number(),
        'gender': random.choice(['Male', 'Female', 'Other']),
        'date_of_birth': fake.date_of_birth(minimum_age=18, maximum_age=65).strftime('%Y-%m-%d'),
        'signup_date': fake.date_between(start_date='-5y', end_date='today').strftime('%Y-%m-%d'),
        'is_active': random.choice([True, True, True, False]),  # 75% active
        'segment': random.choice(['VIP', 'Premium', 'Regular', 'Regular', 'New', 'Churned']),
    })
df_customers = pd.DataFrame(customers)
# Introduce some dirty data
df_customers.loc[df_customers.sample(frac=0.03).index, 'phone'] = None
df_customers.loc[df_customers.sample(frac=0.02).index, 'gender'] = None
df_customers.to_csv('data/raw_customers.csv', index=False)
print(f"raw_customers.csv → {len(df_customers)} rows")

# ── 2. ADDRESSES ──────────────────────────────────────────────
cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai',
          'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Surat']
states = {'Mumbai': 'Maharashtra', 'Delhi': 'Delhi', 'Bangalore': 'Karnataka',
          'Hyderabad': 'Telangana', 'Chennai': 'Tamil Nadu', 'Kolkata': 'West Bengal',
          'Pune': 'Maharashtra', 'Ahmedabad': 'Gujarat', 'Jaipur': 'Rajasthan', 'Surat': 'Gujarat'}
addresses = []
addr_id = 1
for cid in range(1, NUM_CUSTOMERS + 1):
    num_addr = random.choices([1, 2, 3], weights=[60, 30, 10])[0]
    for j in range(num_addr):
        city = random.choice(cities)
        addresses.append({
            'address_id': addr_id,
            'customer_id': cid,
            'address_line': fake.street_address(),
            'city': city,
            'state': states[city],
            'pincode': fake.postcode(),
            'address_type': 'Home' if j == 0 else random.choice(['Work', 'Other']),
            'is_default': j == 0,
        })
        addr_id += 1
df_addresses = pd.DataFrame(addresses)
df_addresses.to_csv('data/raw_addresses.csv', index=False)
print(f"raw_addresses.csv → {len(df_addresses)} rows")

# ── 3. CATEGORIES ─────────────────────────────────────────────
categories = [
    (1, 'Electronics', None), (2, 'Clothing', None), (3, 'Books', None),
    (4, 'Home & Kitchen', None), (5, 'Beauty', None), (6, 'Sports', None),
    (7, 'Mobiles', 1), (8, 'Laptops', 1), (9, 'TVs', 1),
    (10, 'Men', 2), (11, 'Women', 2), (12, 'Kids', 2),
    (13, 'Fiction', 3), (14, 'Non-Fiction', 3),
    (15, 'Kitchen', 4), (16, 'Furniture', 4),
    (17, 'Skincare', 5), (18, 'Haircare', 5),
    (19, 'Cricket', 6), (20, 'Fitness', 6),
]
df_categories = pd.DataFrame(categories, columns=['category_id', 'category_name', 'parent_category_id'])
df_categories.to_csv('data/raw_categories.csv', index=False)
print(f"raw_categories.csv → {len(df_categories)} rows")

# ── 4. BRANDS ─────────────────────────────────────────────────
brand_data = [
    ('Samsung', 'South Korea', 'Premium'), ('Apple', 'USA', 'Luxury'),
    ('OnePlus', 'China', 'Premium'), ('Boat', 'India', 'Budget'),
    ('Nike', 'USA', 'Premium'), ('Adidas', 'Germany', 'Premium'),
    ('Levi\'s', 'USA', 'Premium'), ('Fabindia', 'India', 'Budget'),
    ('Penguin', 'UK', 'Budget'), ('HarperCollins', 'USA', 'Budget'),
    ('Prestige', 'India', 'Budget'), ('Philips', 'Netherlands', 'Premium'),
    ('Lakme', 'India', 'Budget'), ('L\'Oreal', 'France', 'Premium'),
    ('MRF', 'India', 'Budget'), ('Cosco', 'India', 'Budget'),
]
df_brands = pd.DataFrame([(i+1, b[0], b[1], b[2]) for i, b in enumerate(brand_data)],
    columns=['brand_id', 'brand_name', 'country_of_origin', 'tier'])
df_brands.to_csv('data/raw_brands.csv', index=False)
print(f"raw_brands.csv → {len(df_brands)} rows")

# ── 5. SUPPLIERS ──────────────────────────────────────────────
suppliers = []
for i in range(1, 51):
    city = random.choice(cities)
    suppliers.append({
        'supplier_id': i,
        'supplier_name': fake.company(),
        'contact_email': fake.company_email(),
        'city': city,
        'state': states[city],
        'lead_time_days': random.randint(2, 15),
        'is_active': random.choice([True, True, True, False]),
    })
df_suppliers = pd.DataFrame(suppliers)
df_suppliers.to_csv('data/raw_suppliers.csv', index=False)
print(f"raw_suppliers.csv → {len(df_suppliers)} rows")

# ── 6. PRODUCTS ───────────────────────────────────────────────
product_names = {
    7: ['Galaxy S24', 'iPhone 15', 'OnePlus 12', 'Redmi Note 13', 'Pixel 8'],
    8: ['MacBook Air', 'Dell XPS 15', 'HP Pavilion', 'Lenovo ThinkPad', 'Asus VivoBook'],
    9: ['Samsung 55" QLED', 'LG OLED 65"', 'Sony Bravia 43"', 'Mi TV 4X', 'OnePlus TV 50"'],
    10: ['Levi\'s 511 Jeans', 'Nike Polo', 'Adidas T-Shirt', 'Fabindia Kurta', 'Van Heusen Shirt'],
    11: ['Saree Silk', 'Kurti Set', 'Nike Leggings', 'Zara Dress', 'H&M Top'],
    12: ['Kids T-Shirt', 'School Bag', 'Jeans for Boys', 'Frock for Girls', 'Kids Sneakers'],
    13: ['Atomic Habits', 'The Alchemist', '1984', 'Harry Potter', 'Dune'],
    14: ['Sapiens', 'Thinking Fast and Slow', 'Zero to One', 'Deep Work', 'Rich Dad Poor Dad'],
    15: ['Prestige Cooker', 'Philips Mixer', 'Non-stick Pan Set', 'Knife Set', 'Dinner Set'],
    16: ['Study Table', 'Office Chair', 'Bookshelf', 'Wardrobe', 'Sofa 3-Seater'],
    17: ['Lakme Foundation', 'L\'Oreal Serum', 'Neutrogena Sunscreen', 'Nivea Cream', 'Biotique Facewash'],
    18: ['Head & Shoulders', 'Dove Conditioner', 'Mamaearth Oil', 'Tresemme Shampoo', 'Pantene Mask'],
    19: ['SG Cricket Bat', 'MRF Genius Bat', 'Cosco Cricket Ball', 'Batting Gloves', 'Cricket Kit'],
    20: ['Yoga Mat', 'Dumbell Set 5kg', 'Resistance Bands', 'Treadmill', 'Protein Shaker'],
}
products = []
pid = 1
for cat_id, names in product_names.items():
    for name in names:
        brand_id = random.randint(1, 16)
        supplier_id = random.randint(1, 50)
        price = round(random.uniform(199, 149999), 2)
        products.append({
            'product_id': pid,
            'product_name': name,
            'category_id': cat_id,
            'brand_id': brand_id,
            'supplier_id': supplier_id,
            'price': price,
            'cost_price': round(price * random.uniform(0.4, 0.7), 2),
            'weight_kg': round(random.uniform(0.1, 25), 2),
            'is_active': random.choice([True, True, True, True, False]),
            'launch_date': fake.date_between(start_date='-4y', end_date='-30d').strftime('%Y-%m-%d'),
        })
        pid += 1
df_products = pd.DataFrame(products)
df_products.to_csv('data/raw_products.csv', index=False)
print(f"raw_products.csv → {len(df_products)} rows")

# ── 7. INVENTORY ──────────────────────────────────────────────
warehouses = ['Mumbai WH', 'Delhi WH', 'Bangalore WH', 'Hyderabad WH', 'Chennai WH']
inventory = []
inv_id = 1
for pid in df_products['product_id']:
    for wh in random.sample(warehouses, k=random.randint(1, 3)):
        inventory.append({
            'inventory_id': inv_id,
            'product_id': pid,
            'warehouse': wh,
            'quantity_available': random.randint(0, 500),
            'reorder_point': random.randint(10, 50),
            'last_updated': fake.date_between(start_date='-30d', end_date='today').strftime('%Y-%m-%d'),
        })
        inv_id += 1
df_inventory = pd.DataFrame(inventory)
df_inventory.to_csv('data/raw_inventory.csv', index=False)
print(f"raw_inventory.csv → {len(df_inventory)} rows")

# ── 8. ORDERS ─────────────────────────────────────────────────
NUM_ORDERS = 50000
statuses = ['Delivered', 'Delivered', 'Delivered', 'Shipped', 'Processing', 'Cancelled', 'Returned']
devices = ['Android App', 'iOS App', 'Desktop Web', 'Mobile Web']
payment_methods = ['UPI', 'UPI', 'Credit Card', 'Debit Card', 'COD', 'Net Banking', 'Wallet']

orders = []
order_items = []
payments = []
returns = []
deliveries = []
couriers = ['BlueDart', 'Delhivery', 'DTDC', 'Ekart', 'Amazon Logistics']

item_id = 1
pay_id = 1
ret_id = 1
del_id = 1

for oid in range(1, NUM_ORDERS + 1):
    cid = random.randint(1, NUM_CUSTOMERS)
    order_date = fake.date_between(start_date='-3y', end_date='today')
    status = random.choices(statuses, weights=[50,50,50,15,10,8,5])[0]
    device = random.choice(devices)
    num_items = random.choices([1,2,3,4,5], weights=[40,30,15,10,5])[0]
    order_products = random.sample(list(df_products['product_id']), k=min(num_items, len(df_products)))
    total_amount = 0
    discount_total = 0

    for prod_id in order_products:
        price = float(df_products[df_products['product_id'] == prod_id]['price'].values[0])
        qty = random.randint(1, 3)
        discount = round(random.uniform(0, 0.3) * price * qty, 2)
        item_total = round(price * qty - discount, 2)
        total_amount += item_total
        discount_total += discount
        order_items.append({
            'item_id': item_id,
            'order_id': oid,
            'product_id': prod_id,
            'quantity': qty,
            'unit_price': price,
            'discount_amount': discount,
            'item_total': item_total,
        })
        item_id += 1

    total_amount = round(total_amount, 2)
    orders.append({
        'order_id': oid,
        'customer_id': cid,
        'order_date': order_date.strftime('%Y-%m-%d'),
        'status': status,
        'total_amount': total_amount,
        'discount_total': round(discount_total, 2),
        'device': device,
        'coupon_code': random.choice([None, None, None, 'SAVE10', 'FLAT200', 'NEWUSER']),
    })

    # Payment
    method = random.choice(payment_methods)
    pay_status = 'Success' if status != 'Cancelled' else random.choice(['Success', 'Failed', 'Refunded'])
    payments.append({
        'payment_id': pay_id,
        'order_id': oid,
        'payment_method': method,
        'payment_status': pay_status,
        'amount': total_amount,
        'payment_date': order_date.strftime('%Y-%m-%d'),
        'gateway': random.choice(['Razorpay', 'PayU', 'Paytm', 'CCAvenue']),
    })
    pay_id += 1

    # Delivery
    expected = order_date + timedelta(days=random.randint(2, 7))
    actual = expected + timedelta(days=random.randint(-1, 3)) if status == 'Delivered' else None
    deliveries.append({
        'delivery_id': del_id,
        'order_id': oid,
        'courier': random.choice(couriers),
        'tracking_number': fake.bothify(text='??########'),
        'expected_delivery_date': expected.strftime('%Y-%m-%d'),
        'actual_delivery_date': actual.strftime('%Y-%m-%d') if actual else None,
        'delivery_status': status if status in ['Delivered', 'Shipped'] else 'Pending',
    })
    del_id += 1

    # Returns
    if status == 'Returned':
        return_date = order_date + timedelta(days=random.randint(3, 15))
        returns.append({
            'return_id': ret_id,
            'order_id': oid,
            'return_date': return_date.strftime('%Y-%m-%d'),
            'reason': random.choice(['Defective', 'Wrong Item', 'Not as Described', 'Changed Mind', 'Size Issue']),
            'refund_status': random.choice(['Processed', 'Pending', 'Rejected']),
            'refund_amount': total_amount,
        })
        ret_id += 1

df_orders = pd.DataFrame(orders)
df_order_items = pd.DataFrame(order_items)
df_payments = pd.DataFrame(payments)
df_returns = pd.DataFrame(returns)
df_deliveries = pd.DataFrame(deliveries)

# Introduce dirty data in orders
df_orders.loc[df_orders.sample(frac=0.02).index, 'coupon_code'] = '  '
df_orders.loc[df_orders.sample(frac=0.01).index, 'total_amount'] = None

df_orders.to_csv('data/raw_orders.csv', index=False)
df_order_items.to_csv('data/raw_order_items.csv', index=False)
df_payments.to_csv('data/raw_payments.csv', index=False)
df_returns.to_csv('data/raw_returns.csv', index=False)
df_deliveries.to_csv('data/raw_deliveries.csv', index=False)

print(f"raw_orders.csv       → {len(df_orders)} rows")
print(f"raw_order_items.csv  → {len(df_order_items)} rows")
print(f"raw_payments.csv     → {len(df_payments)} rows")
print(f"raw_returns.csv      → {len(df_returns)} rows")
print(f"raw_deliveries.csv   → {len(df_deliveries)} rows")
print("\nAll data generated successfully!")