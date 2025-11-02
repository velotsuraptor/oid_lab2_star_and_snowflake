DROP SCHEMA IF EXISTS snowflake CASCADE;
CREATE SCHEMA snowflake;

CREATE TABLE snowflake.dim_date (
    date_key  date PRIMARY KEY,
    year      smallint NOT NULL,
    quarter   smallint NOT NULL,
    month     smallint NOT NULL,
    day       smallint NOT NULL
);

CREATE TABLE snowflake.dim_category (
    category_key  serial PRIMARY KEY,
    category_name text NOT NULL
);

CREATE TABLE snowflake.dim_subcategory (
    subcategory_key  serial PRIMARY KEY,
    subcategory_name text NOT NULL,
    category_key     int NOT NULL REFERENCES snowflake.dim_category(category_key)
);

CREATE TABLE snowflake.dim_brand (
    brand_key  serial PRIMARY KEY,
    brand_name text NOT NULL
);

CREATE TABLE snowflake.dim_product (
    product_key     serial PRIMARY KEY,
    product_name    text NOT NULL,
    subcategory_key int NOT NULL REFERENCES snowflake.dim_subcategory(subcategory_key),
    brand_key       int NOT NULL REFERENCES snowflake.dim_brand(brand_key)
);

CREATE TABLE snowflake.dim_country (
    country_key  serial PRIMARY KEY,
    country_name text NOT NULL
);

CREATE TABLE snowflake.dim_region (
    region_key   serial PRIMARY KEY,
    region_name  text NOT NULL,
    country_key  int NOT NULL REFERENCES snowflake.dim_country(country_key)
);

CREATE TABLE snowflake.dim_city (
    city_key   serial PRIMARY KEY,
    city_name  text NOT NULL,
    region_key int NOT NULL REFERENCES snowflake.dim_region(region_key)
);

CREATE TABLE snowflake.dim_store (
    store_key  serial PRIMARY KEY,
    store_name text NOT NULL,
    city_key   int NOT NULL REFERENCES snowflake.dim_city(city_key)
);

CREATE TABLE snowflake.dim_customer_type (
    customer_type_key  serial PRIMARY KEY,
    customer_type      text NOT NULL
);

CREATE TABLE snowflake.dim_customer (
    customer_key      serial PRIMARY KEY,
    customer_name     text NOT NULL,
    customer_type_key int NOT NULL REFERENCES snowflake.dim_customer_type(customer_type_key)
);

CREATE TABLE snowflake.fact_sales (
    id            bigserial PRIMARY KEY,
    date_key      date NOT NULL REFERENCES snowflake.dim_date(date_key),
    product_key   int  NOT NULL REFERENCES snowflake.dim_product(product_key),
    customer_key  int  NOT NULL REFERENCES snowflake.dim_customer(customer_key),
    store_key     int  NOT NULL REFERENCES snowflake.dim_store(store_key),
    qty           int  NOT NULL,
    unit_price    numeric(10,2) NOT NULL
);

CREATE INDEX ON snowflake.fact_sales(date_key);
CREATE INDEX ON snowflake.fact_sales(product_key);
CREATE INDEX ON snowflake.fact_sales(customer_key);
CREATE INDEX ON snowflake.fact_sales(store_key);
