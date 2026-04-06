# E-Commerce Data Warehouse

A production-style data warehouse simulating how companies like Flipkart
and Amazon structure their internal data.

## Project Structure
ecommerce-warehouse/
├── generate_data.py   # generates 12 raw CSVs using Faker
├── transform.py       # cleans and loads all 20 tables into PostgreSQL
└── data/              # raw CSVs (gitignored)

## Database Design
- **Database:** PostgreSQL (ecommerce_db)
- **Schemas:** 5 (raw, customers, products, orders, analytics)
- **Tables:** 20
- **Rows:** ~270,000 across all tables

## The 5 Schemas

| Schema | Tables | Purpose |
|---|---|---|
| raw | 3 | Staging — dirty data as-is from source |
| customers | 4 | Cleaned customer, address, segment, device |
| products | 5 | Product, category, brand, supplier, inventory |
| orders | 5 | Orders, items, payments, returns, delivery |
| analytics | 3 | Pre-aggregated daily sales, product perf, customer LTV |

## Tech Stack
- Python 3.14, Pandas, SQLAlchemy, psycopg2
- PostgreSQL 18
- Faker (Indian locale) for data generation

## Key Concepts Learned
- Multi-schema data warehouse design
- Star schema with dimensions and facts
- Cross-schema foreign key relationships
- ETL pipeline with dirty data cleaning
- Pre-aggregated analytics tables