DROP SCHEMA IF EXISTS star CASCADE;
CREATE SCHEMA star;

CREATE TABLE star.dim_date (
    date_key   date PRIMARY KEY,
    year       smallint NOT NULL,
    quarter    smallint NOT NULL,
    month      smallint NOT NULL,
    day        smallint NOT NULL
);

CREATE TABLE star.dim_product (
    product_key   int PRIMARY KEY,
    product_name  text NOT NULL,
    subcategory   text NOT NULL,
    category      text NOT NULL,
    brand         text NOT NULL
);

CREATE TABLE star.dim_customer (
    customer_key  int PRIMARY KEY,
    customer_name text NOT NULL,
    customer_type text NOT NULL    -- B2C / B2B / VIP
);

CREATE TABLE star.dim_store (
    store_key   int PRIMARY KEY,
    store_name  text NOT NULL,
    city        text NOT NULL,
    region      text NOT NULL,
    country     text NOT NULL
);

CREATE TABLE star.fact_sales (
    id           bigserial PRIMARY KEY,
    date_key     date NOT NULL REFERENCES star.dim_date(date_key),
    product_key  int  NOT NULL REFERENCES star.dim_product(product_key),
    customer_key int  NOT NULL REFERENCES star.dim_customer(customer_key),
    store_key    int  NOT NULL REFERENCES star.dim_store(store_key),
    qty          int  NOT NULL,
    unit_price   numeric(10,2) NOT NULL
);

CREATE INDEX ON star.fact_sales(date_key);
CREATE INDEX ON star.fact_sales(product_key);
CREATE INDEX ON star.fact_sales(customer_key);
CREATE INDEX ON star.fact_sales(store_key);
