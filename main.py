import time, random
from getpass import getpass
from pathlib import Path
import psycopg2
from psycopg2.extras import execute_values

DB_NAME = "oid_lab2"
DB_USER = "postgres"
DB_HOST = "127.0.0.1"
DB_PORT = 5432

N_PRODUCTS  = 80
N_CUSTOMERS = 400
N_STORES    = 25
N_FACT      = 60_000
YEARS       = [2023, 2024]
MONTHS      = list(range(1, 13))

CATEGORIES = ["Electronics", "Home", "Fashion"]
SUBCATS = {
    "Electronics": ["Phones", "Laptops", "TV"],
    "Home": ["Kitchen", "Bedroom"],
    "Fashion": ["Men", "Women"]
}
BRANDS = ["BrandA", "BrandB", "BrandC"]
COUNTRIES = ["Ukraine", "Poland"]
REGIONS = ["Kyiv region", "Lviv region", "Mazovia"]
CITIES = ["Kyiv", "Lviv", "Warsaw", "Odesa", "Kharkiv"]
CUST_TYPES = ["B2C", "B2B", "VIP"]


def connect():
    pw = getpass("Password for postgres: ")
    return psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=pw,
        host=DB_HOST,
        port=DB_PORT,
    )

def run_sql(cur, filename: str):
    sql = Path(filename).read_text(encoding="utf-8")
    cur.execute(sql)

def bench(fn):
    t0 = time.perf_counter()
    fn()
    return time.perf_counter() - t0


def load_star(cur):
    # dates
    rows = []
    for y in YEARS:
        for m in MONTHS:
            d = f"{y}-{m:02d}-01"
            q = (m - 1) // 3 + 1
            rows.append((d, y, q, m, 1))
    execute_values(cur, """
        INSERT INTO star.dim_date(date_key,year,quarter,month,day) VALUES %s
    """, rows)

    # products
    rows = []
    pkey = 1
    for cat in CATEGORIES:
        for sub in SUBCATS[cat]:
            for _ in range(5):  # по 5 товарів на підкатегорію
                rows.append((pkey, f"{sub} {pkey}", sub, cat, random.choice(BRANDS)))
                pkey += 1
    execute_values(cur, """
        INSERT INTO star.dim_product(product_key,product_name,subcategory,category,brand) VALUES %s
    """, rows)

    # customers
    rows = [(i, f"Customer {i}", random.choice(CUST_TYPES)) for i in range(1, N_CUSTOMERS+1)]
    execute_values(cur, """
        INSERT INTO star.dim_customer(customer_key,customer_name,customer_type) VALUES %s
    """, rows)

    # stores
    rows = []
    for i in range(1, N_STORES+1):
        city = random.choice(CITIES)
        region = random.choice(REGIONS)
        country = random.choice(COUNTRIES)
        rows.append((i, f"Store {i}", city, region, country))
    execute_values(cur, """
        INSERT INTO star.dim_store(store_key,store_name,city,region,country) VALUES %s
    """, rows)

    # fact
    fact_rows = []
    date_keys = [f"{y}-{m:02d}-01" for y in YEARS for m in MONTHS]
    product_keys = list(range(1, pkey))
    for _ in range(N_FACT):
        fact_rows.append((
            random.choice(date_keys),
            random.choice(product_keys),
            random.randint(1, N_CUSTOMERS),
            random.randint(1, N_STORES),
            random.randint(1, 5),
            round(random.uniform(10, 200), 2),
        ))
    execute_values(cur, """
        INSERT INTO star.fact_sales(date_key,product_key,customer_key,store_key,qty,unit_price)
        VALUES %s
    """, fact_rows, page_size=10_000)


def load_snowflake(cur):
    # dates
    rows = []
    for y in YEARS:
        for m in MONTHS:
            d = f"{y}-{m:02d}-01"
            q = (m - 1)//3 + 1
            rows.append((d, y, q, m, 1))
    execute_values(cur, """
        INSERT INTO snowflake.dim_date(date_key,year,quarter,month,day) VALUES %s
    """, rows)

    # category
    rows = [(i+1, c) for i, c in enumerate(CATEGORIES)]
    execute_values(cur, "INSERT INTO snowflake.dim_category(category_key,category_name) VALUES %s", rows)

    # subcategory
    sub_rows = []
    sub_id = 1
    for cat_id, cat in enumerate(CATEGORIES, start=1):
        for sub in SUBCATS[cat]:
            sub_rows.append((sub_id, sub, cat_id))
            sub_id += 1
    execute_values(cur, """
        INSERT INTO snowflake.dim_subcategory(subcategory_key,subcategory_name,category_key) VALUES %s
    """, sub_rows)

    # brand
    rows = [(i+1, b) for i, b in enumerate(BRANDS)]
    execute_values(cur, "INSERT INTO snowflake.dim_brand(brand_key,brand_name) VALUES %s", rows)

    # product
    rows = []
    prod_id = 1
    for sub in sub_rows:
        sub_id = sub[0]
        for _ in range(5):
            rows.append((prod_id, f"Product {prod_id}", sub_id, random.randint(1, len(BRANDS))))
            prod_id += 1
    execute_values(cur, """
        INSERT INTO snowflake.dim_product(product_key,product_name,subcategory_key,brand_key) VALUES %s
    """, rows)

    # country
    rows = [(i+1, c) for i, c in enumerate(COUNTRIES)]
    execute_values(cur, "INSERT INTO snowflake.dim_country(country_key,country_name) VALUES %s", rows)

    # region
    rows = [(i+1, r, 1) for i, r in enumerate(REGIONS)]
    execute_values(cur, "INSERT INTO snowflake.dim_region(region_key,region_name,country_key) VALUES %s", rows)

    # city
    rows = []
    for i, c in enumerate(CITIES, start=1):
        rows.append((i, c, random.randint(1, len(REGIONS))))
    execute_values(cur, "INSERT INTO snowflake.dim_city(city_key,city_name,region_key) VALUES %s", rows)

    # store
    rows = []
    for i in range(1, N_STORES+1):
        rows.append((i, f"Store {i}", random.randint(1, len(CITIES))))
    execute_values(cur, "INSERT INTO snowflake.dim_store(store_key,store_name,city_key) VALUES %s", rows)

    # customer types
    rows = [(i+1, t) for i, t in enumerate(CUST_TYPES)]
    execute_values(cur, "INSERT INTO snowflake.dim_customer_type(customer_type_key,customer_type) VALUES %s", rows)

    # customers
    rows = [(i, f"Customer {i}", random.randint(1, len(CUST_TYPES))) for i in range(1, N_CUSTOMERS+1)]
    execute_values(cur, "INSERT INTO snowflake.dim_customer(customer_key,customer_name,customer_type_key) VALUES %s", rows)

    # facts
    fact_rows = []
    date_keys = [f"{y}-{m:02d}-01" for y in YEARS for m in MONTHS]
    product_keys = list(range(1, prod_id))
    for _ in range(N_FACT):
        fact_rows.append((
            random.choice(date_keys),
            random.choice(product_keys),
            random.randint(1, N_CUSTOMERS),
            random.randint(1, N_STORES),
            random.randint(1, 5),
            round(random.uniform(10, 200), 2),
        ))
    execute_values(cur, """
        INSERT INTO snowflake.fact_sales(date_key,product_key,customer_key,store_key,qty,unit_price)
        VALUES %s
    """, fact_rows, page_size=10_000)


Q1_STAR = """
SELECT d.year, p.category, SUM(f.qty*f.unit_price) AS revenue
FROM star.fact_sales f
JOIN star.dim_date d ON d.date_key = f.date_key
JOIN star.dim_product p ON p.product_key = f.product_key
GROUP BY d.year, p.category
ORDER BY d.year, p.category;
"""

Q1_SNOW = """
SELECT d.year, c.category_name, SUM(f.qty*f.unit_price) AS revenue
FROM snowflake.fact_sales f
JOIN snowflake.dim_date d ON d.date_key = f.date_key
JOIN snowflake.dim_product p ON p.product_key = f.product_key
JOIN snowflake.dim_subcategory s ON s.subcategory_key = p.subcategory_key
JOIN snowflake.dim_category   c ON c.category_key = s.category_key
GROUP BY d.year, c.category_name
ORDER BY d.year, c.category_name;
"""

def bench_query(cur, sql):
    t0 = time.perf_counter()
    cur.execute(sql)
    cur.fetchall()
    return time.perf_counter() - t0


def main():
    with connect() as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            run_sql(cur, "01_star.sql")
            run_sql(cur, "02_snowflake.sql")

            print("load STAR ...", end=" ")
            print(f"{bench(lambda: load_star(cur)):.2f}s")

            print("load SNOWFLAKE ...", end=" ")
            print(f"{bench(lambda: load_snowflake(cur)):.2f}s")

            print("-- revenue by year by category --")
            t_star = bench_query(cur, Q1_STAR)
            t_snow = bench_query(cur, Q1_SNOW)
            print(f"star {t_star:.2f}s | snowflake {t_snow:.2f}s")
            cur.execute("SELECT COUNT(*) FROM star.fact_sales")
            star_cnt = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM snowflake.fact_sales")
            snow_cnt = cur.fetchone()[0]
            print(f"rows: star={star_cnt}, snowflake={snow_cnt}")
            cur.execute("ANALYZE star.fact_sales; ANALYZE snowflake.fact_sales;")


if __name__ == "__main__":
    main()
