import pandas as pd
from sqlalchemy import create_engine, text

# ── CONNECTION ─────────────────────────────────────────────────
engine = create_engine('postgresql://postgres:lila-0001@localhost:5432/ecommerce_db')

def load(df, schema, table):
    df.to_sql(table, engine, schema=schema, if_exists='append', index=False)
    print(f"  ✓ {schema}.{table} → {len(df)} rows loaded")

print("Starting transform & load...\n")

# ══════════════════════════════════════════
# STEP 1 — RAW SCHEMA (load as-is, minimal clean)
# ══════════════════════════════════════════
print("[ RAW ]")

orders_raw = pd.read_csv('data/raw_orders.csv')
customers_raw = pd.read_csv('data/raw_customers.csv')
products_raw = pd.read_csv('data/raw_products.csv')

# minimal clean — just strip whitespace from coupon_code
orders_raw['coupon_code'] = orders_raw['coupon_code'].str.strip().replace('', None)

load(customers_raw, 'raw', 'raw_customers')
load(products_raw,  'raw', 'raw_products')
load(orders_raw,    'raw', 'raw_orders')

# ══════════════════════════════════════════
# STEP 2 — CUSTOMERS SCHEMA
# ══════════════════════════════════════════
print("\n[ CUSTOMERS ]")

df_cust = pd.read_csv('data/raw_customers.csv')
df_addr = pd.read_csv('data/raw_addresses.csv')

# ── dim_customer_segment ──
segments = df_cust['segment'].dropna().unique()
df_segments = pd.DataFrame({'segment_name': segments})
df_segments.to_sql('dim_customer_segment', engine, schema='customers', if_exists='append', index=False)
print(f"  ✓ customers.dim_customer_segment → {len(df_segments)} rows loaded")

# fetch back segment_id mapping
seg_map = pd.read_sql("SELECT segment_id, segment_name FROM customers.dim_customer_segment", engine)
seg_map = dict(zip(seg_map['segment_name'], seg_map['segment_id']))

# ── dim_device ──
df_orders = pd.read_csv('data/raw_orders.csv')
devices = df_orders['device'].dropna().unique()
df_devices = pd.DataFrame({'device_name': devices})
df_devices.to_sql('dim_device', engine, schema='customers', if_exists='append', index=False)
print(f"  ✓ customers.dim_device → {len(df_devices)} rows loaded")

dev_map = pd.read_sql("SELECT device_id, device_name FROM customers.dim_device", engine)
dev_map = dict(zip(dev_map['device_name'], dev_map['device_id']))

# ── dim_customer ──
df_cust['phone'] = df_cust['phone'].fillna('Unknown')
df_cust['gender'] = df_cust['gender'].fillna('Unknown')
df_cust['segment_id'] = df_cust['segment'].map(seg_map)
df_customer = df_cust[['customer_id','first_name','last_name','email',
                        'phone','gender','date_of_birth','signup_date',
                        'is_active','segment_id']]
load(df_customer, 'customers', 'dim_customer')

# ── dim_address ──
df_addr = df_addr[['address_id','customer_id','address_line','city',
                    'state','pincode','address_type','is_default']]
load(df_addr, 'customers', 'dim_address')

# ══════════════════════════════════════════
# STEP 3 — PRODUCTS SCHEMA
# ══════════════════════════════════════════
print("\n[ PRODUCTS ]")

df_cat  = pd.read_csv('data/raw_categories.csv')
df_brand = pd.read_csv('data/raw_brands.csv')
df_sup  = pd.read_csv('data/raw_suppliers.csv')
df_prod = pd.read_csv('data/raw_products.csv')
df_inv  = pd.read_csv('data/raw_inventory.csv')

# ── dim_category (parent rows first, then children) ──
parents  = df_cat[df_cat['parent_category_id'].isna()]
children = df_cat[df_cat['parent_category_id'].notna()]
load(parents,  'products', 'dim_category')
load(children, 'products', 'dim_category')

# ── dim_brand ──
load(df_brand[['brand_id','brand_name','country_of_origin','tier']],
     'products', 'dim_brand')

# ── dim_supplier ──
load(df_sup[['supplier_id','supplier_name','contact_email',
             'city','state','lead_time_days','is_active']],
     'products', 'dim_supplier')

# ── dim_product ──
load(df_prod[['product_id','product_name','category_id','brand_id',
              'supplier_id','price','cost_price','weight_kg',
              'is_active','launch_date']],
     'products', 'dim_product')

# ── fact_inventory ──
load(df_inv[['inventory_id','product_id','warehouse',
             'quantity_available','reorder_point','last_updated']],
     'products', 'fact_inventory')

# ══════════════════════════════════════════
# STEP 4 — ORDERS SCHEMA
# ══════════════════════════════════════════
print("\n[ ORDERS ]")

df_ord   = pd.read_csv('data/raw_orders.csv')
df_items = pd.read_csv('data/raw_order_items.csv')
df_pay   = pd.read_csv('data/raw_payments.csv')
df_ret   = pd.read_csv('data/raw_returns.csv')
df_del   = pd.read_csv('data/raw_deliveries.csv')

# ── fact_orders ──
df_ord['coupon_code'] = df_ord['coupon_code'].str.strip().replace('', None)
df_ord['total_amount'] = df_ord['total_amount'].fillna(0)
df_ord['device_id'] = df_ord['device'].map(dev_map)
fact_orders = df_ord[['order_id','customer_id','order_date','status',
                       'total_amount','discount_total','device_id','coupon_code']]
load(fact_orders, 'orders', 'fact_orders')

# ── fact_order_items ──
load(df_items[['item_id','order_id','product_id','quantity',
               'unit_price','discount_amount','item_total']],
     'orders', 'fact_order_items')

# ── fact_payments ──
load(df_pay[['payment_id','order_id','payment_method','payment_status',
             'amount','payment_date','gateway']],
     'orders', 'fact_payments')

# ── fact_returns ──
load(df_ret[['return_id','order_id','return_date','reason',
             'refund_status','refund_amount']],
     'orders', 'fact_returns')

# ── dim_delivery ──
load(df_del[['delivery_id','order_id','courier','tracking_number',
             'expected_delivery_date','actual_delivery_date','delivery_status']],
     'orders', 'dim_delivery')

# ══════════════════════════════════════════
# STEP 5 — ANALYTICS SCHEMA (aggregations)
# ══════════════════════════════════════════
print("\n[ ANALYTICS ]")

# ── agg_daily_sales ──
daily = pd.read_sql("""
    SELECT order_date AS sale_date,
           COUNT(*)            AS total_orders,
           SUM(total_amount)   AS total_revenue,
           COUNT(oi.item_id)   AS total_items
    FROM   orders.fact_orders fo
    JOIN   orders.fact_order_items oi USING (order_id)
    GROUP  BY order_date
""", engine)
load(daily, 'analytics', 'agg_daily_sales')

# ── agg_product_performance ──
prod_perf = pd.read_sql("""
    SELECT oi.product_id,
           SUM(oi.quantity)                              AS total_units,
           SUM(oi.item_total)                            AS total_revenue,
           ROUND(COUNT(r.return_id)::numeric /
                 NULLIF(COUNT(DISTINCT fo.order_id),0) * 100, 2) AS return_rate
    FROM   orders.fact_order_items oi
    JOIN   orders.fact_orders fo USING (order_id)
    LEFT JOIN orders.fact_returns r USING (order_id)
    GROUP  BY oi.product_id
""", engine)
load(prod_perf, 'analytics', 'agg_product_performance')

# ── agg_customer_ltv ──
cust_ltv = pd.read_sql("""
    SELECT customer_id,
           SUM(total_amount)              AS total_spend,
           COUNT(*)                       AS order_count,
           ROUND(AVG(total_amount), 2)    AS avg_order_value
    FROM   orders.fact_orders
    GROUP  BY customer_id
""", engine)
load(cust_ltv, 'analytics', 'agg_customer_ltv')

print("\n✅ All done! All 20 tables loaded successfully.")