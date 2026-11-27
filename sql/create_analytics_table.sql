CREATE TABLE IF NOT EXISTS sales_analytics (

    sale_id VARCHAR(20) PRIMARY KEY,

    customer_id VARCHAR(20),
    product_id VARCHAR(20),
    rep_id VARCHAR(20),

    sale_date DATE,
    quantity INTEGER,
    unit_price NUMERIC(12, 2),

    segment VARCHAR(30),
    region_id VARCHAR(20),
    join_date DATE,
    status VARCHAR(20),

    category VARCHAR(50),
    rep_region_id VARCHAR(20),
    hire_date DATE,
    region_name VARCHAR(50),

    total_revenue NUMERIC(14, 2),
    total_cost NUMERIC(14, 2),
    gross_profit NUMERIC(14, 2),

    profit_margin_pct NUMERIC(6, 2),
    discount_pct NUMERIC(6, 2)

);
